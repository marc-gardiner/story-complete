"""Continuity generation mode — the test plan the spec graph already contains.

Spec: `universes/story-complete/objects/object.test-continuity.md` and
`universes/story-complete/scenes/scene.test-suite-generated.md`. This module delivers
that scene's two world changes — `test-stubs-emitted` and `coverage-map-computed` —
and nothing beyond them. Layers 0-4 (extraction, manifest conformance, reference
resolution, assertion matching, semantic adequacy) are later slices.

Three things make this a read rather than an authoring act, because the scene *is*
the fixture (Rule #2):

    ## Setup             -> the fixture setup
    preconditions        -> the setup chain, resolved through upstream world_change
    ## Expected Outcomes -> the assertion list, keyed on stable outcome IDs
    ## When It Goes Wrong-> the adversarial case set
    rules_in_effect      -> the NFR checks
    pass_threshold       -> the pass bar

The output is a **language-neutral test plan**, not runnable test code. Story Complete
produces validated input; the harness generates artifacts. Layer 0 extraction is
runner-native and client-side, so the plan describes what must be true and leaves the
rendering to whatever runner the consumer already has.

No LLM is invoked. Generation is deterministic: the same universe produces byte-identical
output on every run, which is what makes the golden fixture possible and what lets a
later run diff its coverage against this one.

Continuity applies to the **product-spec genre only**, gated by `continuity_applies` in
`meta.genre-profiles.yaml`. A universe outside it is refused by name; it is never
answered with an empty plan, which would be indistinguishable from a clean one.
"""

from __future__ import annotations

if __package__ in (None, ""):  # executed as a script
    import runpy
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    runpy.run_module("tools.continuity_plan", run_name="__main__")
    raise SystemExit(0)


import argparse
import json
import re
import sys
from pathlib import Path

from nsm._node_io import load_nodes
from nsm.validate import validate_universe
from tools.serialize import build_universe_payload, resolve_variables

# Statuses that carry nothing assertable. A stub declares intent, not behaviour;
# generating a test for one invents coverage that the spec never claimed.
_UNTESTABLE_STATUSES = frozenset({"stub", "deprecated"})

_PLAN_VERSION = "1.0"


class ContinuityRefused(Exception):
    """Base for every reason generation refuses to run.

    A refusal is always raised, never returned as an empty plan: an empty result is
    indistinguishable from a clean one, and reading absence as approval is the failure
    BR-G12 names at the universe root.
    """


class SpecNotValidError(ContinuityRefused):
    """The universe does not validate, so it cannot be a conformance baseline.

    Stubs generated from an incoherent graph assert incoherent things — an
    unsatisfiable precondition becomes a setup step that can never be reached, and
    the resulting suite is green about the wrong world. Refusing is the only honest
    outcome (`scene.test-suite-generated` § When It Goes Wrong).
    """


class GenreNotApplicableError(ContinuityRefused):
    """The universe's genre declares no implementation for Continuity to check.

    Continuity checks a spec against a running implementation. A game campaign and a
    serialized drama have none, so every scene would be reported uncovered by a test
    suite that was never supposed to exist — the category error ADR 0008 corrected for
    telemetry, one level up (`scene.test-suite-generated` § When It Goes Wrong).
    """


def _continuity_applies(genre: str) -> bool:
    """Whether the Continuity arm runs for this genre, per the genre profile registry.

    The genre is read, never assumed: `continuity_applies` lives in
    `meta.genre-profiles.yaml` § check_override_keys, so a genre that opts in later
    needs no change here (Rule #5 — meta files are the source of truth for schemas).
    Absent from a profile it defaults to suppressed, which also covers a universe with
    no genre at all: a capability is opted into, never inherited.
    """
    from nsm._common import _get_genre_profile, _load_check_override_keys

    registry = _load_check_override_keys()
    default = (registry.get("continuity_applies") or {}).get("default", "suppressed")
    overrides = _get_genre_profile(genre).get("check_overrides") or {}
    return overrides.get("continuity_applies", default) != "suppressed"


def _applicable_genres() -> list[str]:
    """The genres whose profiles opt into Continuity — named in the refusal message.

    Derived rather than listed, so the refusal cannot claim a set that has drifted from
    the registry it is quoting.
    """
    from nsm._common import _load_genre_profiles

    return sorted(g for g in _load_genre_profiles() if _continuity_applies(g))


def _prose_bullets(section: str) -> list[str]:
    """Top-level `- ` bullets of a prose section, joined across wrapped lines."""
    bullets: list[str] = []
    for line in section.splitlines():
        stripped = line.strip()
        if stripped.startswith("- "):
            bullets.append(stripped[2:].strip())
        elif bullets and stripped and not stripped.startswith("#"):
            bullets[-1] += " " + stripped
    return bullets


def _strip_severity(text: str) -> str:
    """Drop a legacy trailing `severity:` marker from outcome prose.

    The field is gone (ADR 0008) and the corpus markers were stripped with it, but a
    consuming repo may still carry the old convention in un-migrated scenes. Dropping
    it here keeps their assertions readable rather than shipping a dead annotation
    into the plan.
    """
    text = re.sub(r"\s*`severity:\s*\w+`\s*$", "", text)
    return re.sub(r"\s*\*\*Severity:\s*\w+\*\*\s*[—-]?\s*$", "", text).strip()


def _assertions(header: dict, sections: dict) -> tuple[list[dict], bool]:
    """The assertion list, and whether Layer 3 can run against it.

    Structured `expected_outcomes[]` entries carry stable IDs, so coverage is later
    checkable by set membership. A scene that predates the structured format still
    produces assertions — dropping them would understate what the spec asks for — but
    they are marked untraceable, and Layer 3 is reported as unable to run rather than
    silently degrading into a semantic comparison.
    """
    structured = header.get("expected_outcomes") or []
    if structured:
        return [
            {
                "outcome_id": entry["id"],
                "outcome": _strip_severity(entry.get("outcome", "")),
                # No severity: every outcome is load-bearing (ADR 0008). BR-CT3
                # demands a covering assertion for all of them.
                "traceable": True,
            }
            for entry in structured
        ], True

    prose = sections.get("expected_outcomes", "")
    return [
        {
            "outcome_id": None,
            "outcome": _strip_severity(bullet),
            "traceable": False,
        }
        for bullet in _prose_bullets(prose)
    ], False


def _setup_chain(node: dict) -> list[dict]:
    """The setup chain, from typed preconditions resolved through upstream outcomes.

    A precondition naming an upstream scene and outcome becomes a chained step the
    harness must reach first. An untyped precondition is carried as a free-text
    condition — it is still setup, it just cannot be chained mechanically.
    """
    chain: list[dict] = []
    for pre in node.get("resolved_preconditions") or []:
        # An untyped precondition serializes as a bare string, not a dict — 36 of the
        # corpus's 168 are written this way. It is still setup; it just carries no
        # upstream outcome to chain to, so Layer 2 cannot resolve it to a source scene.
        if isinstance(pre, str):
            chain.append({"condition": pre})
            continue
        if pre.get("source"):
            step = {"from": pre["source"], "outcome": pre.get("outcome")}
            resolved = pre.get("resolved") or {}
            if resolved.get("description"):
                step["description"] = resolved["description"]
            chain.append(step)
        elif pre.get("condition"):
            chain.append({"condition": pre["condition"]})
    return chain


def _adversarial(sections: dict) -> list[dict]:
    """The adversarial case set — `## When It Goes Wrong`, one entry per bold lead."""
    text = sections.get("when_it_goes_wrong", "")
    cases: list[dict] = []
    for block in re.split(r"\n\s*\n", text):
        block = block.strip()
        if not block:
            continue
        lead = re.match(r"\*\*(.+?)\*\*\s*(.*)", block, re.S)
        if lead:
            cases.append({
                "case": lead.group(1).strip(),
                "detail": " ".join(lead.group(2).split()),
            })
        else:
            cases.append({"case": " ".join(block.split()), "detail": ""})
    return cases


def _nfr_checks(header: dict) -> list[str]:
    """NFR checks come from `rules_in_effect` — the rules that govern this scene."""
    return list((header.get("connections") or {}).get("rules_in_effect") or [])


def build_plan(payload: dict) -> dict:
    """Build the test plan from a serialized universe payload.

    Pure: no filesystem, no clock, no network. Sorted throughout, so the output is
    byte-stable for a given input (`scene.test-suite-generated/o3`).
    """
    universe = payload.get("universe", {})
    headers_by_id = {
        n["id"]: (n.get("header") or {}) for n in payload["nodes"] if n.get("id")
    }
    tests: list[dict] = []

    scenes = [
        n for n in payload["nodes"]
        if n.get("type") == "scene" and n.get("status") not in _UNTESTABLE_STATUSES
    ]

    for node in sorted(scenes, key=lambda n: n["id"]):
        header = node.get("header") or {}
        sections = node.get("sections") or {}
        assertions, layer_3_ready = _assertions(header, sections)
        for assertion in assertions:
            assertion["outcome"] = resolve_variables(
                assertion["outcome"], header, headers_by_id
            )
        adversarial = [
            {
                "case": resolve_variables(c["case"], header, headers_by_id),
                "detail": resolve_variables(c["detail"], header, headers_by_id),
            }
            for c in _adversarial(sections)
        ]

        tests.append({
            "scene": node["id"],
            "status": node.get("status", ""),
            "scene_type": header.get("scene_type", ""),
            "coverage_role": header.get("coverage_role", ""),
            # A scene with no declared threshold must still pass everything it
            # asserts; a missing bar is not a lower bar. Checked explicitly against
            # None (not `.get(..., 1.0)` or `X or 1.0`) because an explicit
            # `pass_threshold: null` keeps the key present — Pass 1 blocks that shape
            # (BUG-C01), but this stays belt-and-braces for a plan built without
            # going through Pass 1 first — and `0.0` is itself a legitimate,
            # falsy-but-valid threshold that `or 1.0` would silently override.
            "pass_threshold": (
                header.get("pass_threshold")
                if header.get("pass_threshold") is not None else 1.0
            ),
            "setup": _setup_chain(node),
            "assertions": assertions,
            "adversarial": adversarial,
            "nfr_checks": _nfr_checks(header),
            "layer_3_ready": layer_3_ready,
        })

    # The coverage map is set arithmetic over stable IDs — the Layer 2/3 input.
    scene_map = {t["scene"]: [t["scene"]] for t in tests}
    outcome_map = {
        a["outcome_id"]: [t["scene"]]
        for t in tests
        for a in t["assertions"]
        if a["traceable"]
    }
    untraceable = sorted(t["scene"] for t in tests if not t["layer_3_ready"])

    return {
        "plan_version": _PLAN_VERSION,
        # Deliberately no `generated_at`: the serialized universe stamps one, and
        # propagating it would make every run differ (o3) and churn the golden file.
        "universe": {
            "id": universe.get("id", ""),
            "name": universe.get("name", ""),
            "genre": universe.get("genre", ""),
            "schema_version": universe.get("schema_version", ""),
        },
        "tests": tests,
        "coverage_map": {"scenes": scene_map, "outcomes": outcome_map},
        "summary": {
            "scenes": len(tests),
            "assertions": sum(len(t["assertions"]) for t in tests),
            "traceable_assertions": len(outcome_map),
            "adversarial_cases": sum(len(t["adversarial"]) for t in tests),
            "nfr_checks": sum(len(t["nfr_checks"]) for t in tests),
            "layer_3_ready_scenes": sum(1 for t in tests if t["layer_3_ready"]),
            "untraceable_scenes": untraceable,
        },
    }


def generate(universe_dir: Path, universe_name: str) -> dict:
    """Validate, serialize, and build the plan — the whole of generation mode.

    Validation runs in-process rather than trusting a record written into the export.
    A stamp in a file is a self-report, and rejecting self-reports is the principle
    Layer 0 is built on (BR-CT1); applying it to our own artifact is the same rule one
    level up. It also cannot go stale relative to the universe it describes.
    """
    nodes = load_nodes(universe_dir)
    if not nodes:
        raise SpecNotValidError(
            f"no nodes found in {universe_dir} — there is nothing to generate from"
        )

    result = validate_universe(nodes)
    blocking = [i for i in result.get("all_issues", []) if i.severity == "block"]
    if blocking:
        detail = "; ".join(
            f"{i.node_id} [{i.rule_id or i.field}] {i.reason}" for i in blocking[:3]
        )
        more = "" if len(blocking) <= 3 else f" (+{len(blocking) - 3} more)"
        raise SpecNotValidError(
            f"{universe_name} has {len(blocking)} blocking finding(s) and cannot be a "
            f"conformance baseline — stubs generated from an incoherent graph assert "
            f"incoherent things. Fix validation first. {detail}{more}"
        )

    # Templates are resolved: an assertion reading "{{primary_character.name}}"
    # is not something a harness can check.
    universe_meta, serialized_nodes, edges = build_universe_payload(
        universe_dir, universe_name, resolve_templates=True
    )

    # The genre gate runs *after* validation, not before, because an unvalidated genre
    # is not a fact: `universe.genre` must name a registered profile, and Pass 1 blocks
    # when it does not. Gating first would answer a broken universe with "your genre is
    # ''", which diagnoses the symptom instead of the defect.
    genre = universe_meta.get("genre", "")
    if not _continuity_applies(genre):
        applicable = ", ".join(_applicable_genres())
        raise GenreNotApplicableError(
            f"{universe_name} is genre '{genre or '(none declared)'}', and Continuity "
            f"applies to: {applicable}. Continuity checks a spec against a running "
            f"implementation; this universe declares none, so every scene would be "
            f"reported uncovered by a test suite that was never meant to exist. "
            f"Refusing by name rather than returning an empty plan — an empty plan "
            f"reads as a clean one."
        )

    return build_plan(
        {"universe": universe_meta, "nodes": serialized_nodes, "edges": edges}
    )


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Emit the Continuity test plan for a universe (generation mode)."
    )
    parser.add_argument("--universe", required=True, help="universe directory name")
    parser.add_argument("--output", type=Path, help="write to this path (default: stdout)")
    args = parser.parse_args()

    from nsm._root import resolve_root_or_exit

    # BR-G12: the root is resolved, never assumed — a declared-but-absent root is a
    # blocking failure. It was resolved bare here, so that failure arrived as an
    # unhandled traceback instead of the one-line exit 2 every other CLI gives
    # (BUG-11); `resolve_root_or_exit` is the shared handler.
    root = resolve_root_or_exit(Path.cwd())
    universe_dir = root / args.universe
    if not universe_dir.exists():
        print(f"Error: universe not found: {universe_dir}", file=sys.stderr)
        raise SystemExit(2)

    try:
        plan = generate(universe_dir, args.universe)
    except ContinuityRefused as exc:
        print(f"REFUSED: {exc}", file=sys.stderr)
        raise SystemExit(1)

    text = json.dumps(plan, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.write_text(text, encoding="utf-8")
        s = plan["summary"]
        print(
            f"{args.universe}: {s['scenes']} scenes, {s['assertions']} assertions "
            f"({s['traceable_assertions']} traceable), {s['adversarial_cases']} adversarial, "
            f"{s['nfr_checks']} NFR -> {args.output}"
        )
    else:
        sys.stdout.write(text)


if __name__ == "__main__":
    main()
