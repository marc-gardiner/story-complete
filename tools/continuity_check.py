"""Continuity conformance checking — Layers 2 and 3, and the violation contract.

Spec: `object.test-continuity`, `scene.conformance-gap-detected`,
`scene.conformance-report-produced`; layer taxonomy in `docs/ARCHITECTURE.md`.

Two documents in, one report out:

    spec graph ──> continuity_plan.py ──> test plan  ─┐
                                                      ├─> check() ──> report
    implementation ──> extractor ──> manifest ────────┘

`check()` is **pure**: no filesystem, no clock, no network, no LLM — the same shape
`build_plan` has, and for the same reason. A conformance claim that cannot be reproduced
is not evidence (`scene.conformance-gap-detected/o4`).

    Layer 0  BR-CT1  block  provenance present         (tools/continuity_manifest.py)
    Layer 1  —       block  the manifest conforms      (tools/continuity_manifest.py)
    Layer 2  BR-CT2  block  every reference resolves; every active scene is covered
    Layer 3  BR-CT3  block  every outcome ID appears in some asserts[]
    Layer 3  BR-CT4  warn   adversarial cases have a negative test
    Layer 3  BR-CT5  warn   rules_in_effect are checked
    Layer 3  BR-CT8  block  the declared pass_threshold is met (results[] only)
    Layer 4  BR-CT7  warn   semantic adequacy — SLICE 4, not run here

**Layers short-circuit.** A Layer 2 failure stops the run. Matching assertions against a
manifest whose scene references do not resolve produces noise rather than findings: every
outcome of an unresolvable scene reports unasserted, burying the one reference error that
caused all of them. This mirrors the validator's own "if Pass 2 fails, Pass 3 is skipped".

**Deterministic findings block; semantic findings warn.** Never the reverse. An LLM
judgment never gates a merge — the enforcement principle applied to Continuity itself.
Layer 4 is not implemented here and the report says `semantic_layer: not-run` rather than
leaving its absence to be inferred as a pass.
"""

from __future__ import annotations

if __package__ in (None, ""):  # executed as a script
    import runpy
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    runpy.run_module("tools.continuity_check", run_name="__main__")
    raise SystemExit(0)


import argparse
import json
import sys
from pathlib import Path
from typing import Union

from tools.continuity_manifest import ManifestError, parse_manifest

# 1.1 added `outcome_results` — the per-outcome verdicts the eval-writer records.
# Additive; a consumer reading 1.0 fields still finds them.
REPORT_VERSION = "1.1"

# Statuses the plan already excludes. Restated here only to assert the agreement — the
# checker must not reintroduce a scene the generator deliberately left out.
_UNTESTABLE_STATUSES = frozenset({"stub", "deprecated"})

_PASSING_OUTCOMES = frozenset({"pass"})
# A skip is not a pass. A suite that skips its way to green is the observed/described
# distinction reappearing inside the results array.
_COUNTED_OUTCOMES = frozenset({"pass", "fail", "error", "skip"})


def _finding(rule: str, layer: int, severity: str, scene: str,
             expected: str, actual: str, outcome_id: str = "") -> dict:
    """A violation is an object, never a sentence (`scene.conformance-gap-detected/o2`).

    Field order is fixed so that two runs producing the same findings serialize
    identically — a report a consuming repo diffs must not churn on key order.
    """
    return {
        "rule": rule,
        "layer": layer,
        "severity": severity,
        "scene": scene,
        "outcome_id": outcome_id,
        "expected": expected,
        "actual": actual,
    }


# ─── Layer 2 — reference resolution and scene coverage (BR-CT2) ──────────────

def _layer_2(plan_scenes: dict, manifest: dict) -> list[dict]:
    findings: list[dict] = []

    covering: dict[str, list[dict]] = {}
    for test in manifest["tests"]:
        covering.setdefault(test["scene"], []).append(test)

    # Forward: a manifest entry naming a scene the spec does not contain is a broken
    # reference, not extra credit. It usually means the harness invented a scene ID, and
    # the tests attached to it are covering nothing the spec asked for.
    for scene_id in sorted(covering):
        if scene_id not in plan_scenes:
            findings.append(_finding(
                rule="BR-CT2", layer=2, severity="block", scene=scene_id,
                expected=f"{scene_id} to be a scene in the test plan",
                actual=(
                    f"the manifest has "
                    f"{len(covering[scene_id])} test(s) covering {scene_id}, which the "
                    f"spec graph does not contain"
                ),
            ))

    # Reverse: every active scene needs at least one covering test.
    for scene_id in sorted(plan_scenes):
        if not covering.get(scene_id):
            findings.append(_finding(
                rule="BR-CT2", layer=2, severity="block", scene=scene_id,
                expected=f"at least one test in the manifest carrying scene {scene_id}",
                actual="no test in the extracted manifest covers this scene",
            ))

    return findings


# ─── Layer 3 — assertion matching (BR-CT3, CT4, CT5, CT8) ───────────────────

def _outcome_result(outcome_id: str, tests: list[dict],
                    outcomes_by_test: dict, results: dict) -> str:
    """What this run observed about one outcome. `pass | fail | skip | unknown`.

    The join the eval-writer used to guess at. Continuity judges **tests**; an outcome
    is judged through the tests that assert it, and there are three ways for that to
    produce no verdict, which are three different facts:

      skip     — no test asserts it. BR-CT3 has already blocked on that; it is a
                 coverage gap, not a result.
      unknown  — a test asserts it, but the manifest carries no outcome for that test.
                 A collection-only run answers coverage and not pass/fail, and saying
                 so is the whole of BR-CT8's reasoning applied per outcome.
      fail     — some test asserting it did not pass.

    Every asserting test must pass. An outcome checked three ways and failing one is
    not demonstrated, and "demonstrated" is the only thing an eval_result may claim.
    """
    asserting = [t for t in tests if outcome_id in outcomes_by_test[t["test_id"]]]
    if not asserting:
        return "skip"
    judged = [results[t["test_id"]] for t in asserting if t["test_id"] in results]
    if not judged:
        return "unknown"
    return "pass" if all(o in _PASSING_OUTCOMES for o in judged) else "fail"


def _layer_3(plan_scenes: dict, manifest: dict) -> tuple[list[dict], list[str], dict]:
    findings: list[dict] = []
    unknown: list[str] = []
    outcome_results: dict[str, dict[str, str]] = {}

    covering: dict[str, list[dict]] = {}
    for test in manifest["tests"]:
        covering.setdefault(test["scene"], []).append(test)

    outcomes_by_test = {t["test_id"]: set(t["asserts"]) for t in manifest["tests"]}
    results = {r["test_id"]: r["outcome"] for r in manifest["results"]}

    for scene_id in sorted(plan_scenes):
        scene = plan_scenes[scene_id]
        tests = covering.get(scene_id, [])
        asserted = set().union(*(outcomes_by_test[t["test_id"]] for t in tests)) \
            if tests else set()

        # A scene predating the structured outcome format has no stable IDs, so Layer 3
        # cannot run on it. Saying "conformance unknown" is the honest answer; reporting
        # it clean would be a green result over a check that never happened.
        if not scene.get("layer_3_ready", True):
            unknown.append(scene_id)
            continue

        # BR-CT3 — every outcome is load-bearing (ADR 0008). There is no severity field
        # to read and none is inferred from prose: if it is in the array, it is asserted.
        per_outcome: dict[str, str] = {}
        for assertion in scene.get("assertions") or []:
            outcome_id = assertion.get("outcome_id")
            if not outcome_id or not assertion.get("traceable"):
                continue
            # Judged here, where the tests and their outcomes both are. The eval-writer
            # records this rather than re-deriving it from findings, which is how it
            # came to fan one scene-level boolean across every outcome (BUG-05).
            per_outcome[outcome_id] = _outcome_result(
                outcome_id, tests, outcomes_by_test, results)
            if outcome_id not in asserted:
                findings.append(_finding(
                    rule="BR-CT3", layer=3, severity="block", scene=scene_id,
                    outcome_id=outcome_id,
                    expected=f"an assertion in some test carrying {outcome_id}",
                    actual="no assertion in the extracted manifest carries this outcome ID",
                ))
        if per_outcome:
            outcome_results[scene_id] = per_outcome
        # A run that carries results claims to have answered pass/fail. An outcome it
        # did not judge is then a hole in that claim, not an absence: a partial run
        # reporting pass over it is the unrun-suite failure at smaller scale (BUG-A01).
        # A collection-only run already disclaims pass/fail, so it is not listed.
        if not manifest["collection_only"] and "unknown" in per_outcome.values():
            unknown.append(scene_id)

        # BR-CT4 — warn. Clearable by writing the negative test, unlike a telemetry
        # binding, which is what makes warn defensible here where BR-T1's was not.
        if scene.get("adversarial") and not any(
            t["kind"] == "adversarial" for t in tests
        ):
            findings.append(_finding(
                rule="BR-CT4", layer=3, severity="warn", scene=scene_id,
                expected=(
                    f"a test of kind 'adversarial' covering {scene_id} — the scene "
                    f"declares {len(scene['adversarial'])} When It Goes Wrong case(s)"
                ),
                actual="no covering test declares kind: adversarial",
            ))

        # BR-CT5 — warn.
        checked_nfrs = set().union(*(set(t["nfr_checks"]) for t in tests)) \
            if tests else set()
        for rule_id in sorted(set(scene.get("nfr_checks") or []) - checked_nfrs):
            findings.append(_finding(
                rule="BR-CT5", layer=3, severity="warn", scene=scene_id,
                expected=f"a covering test listing {rule_id} in its nfr_checks",
                actual=f"{rule_id} governs this scene but no covering test checks it",
            ))

        # BR-CT8 — only when the suite was actually run. A collection-only manifest can
        # answer "does it cover?" but not "does it pass?", and an unrun suite reported as
        # passing is BR-G12's failure through another door.
        judged = [results[t["test_id"]] for t in tests if t["test_id"] in results]
        # Read once, for both branches below. Explicit None check, not `.get(..., 1.0)`
        # or `X or 1.0`: an explicit `pass_threshold: null` keeps the key present
        # (BUG-C01), and `0.0` is itself a legitimate, falsy-but-valid threshold that
        # `or 1.0` would override. The BUG-A01 branch was added with `.get(..., 1.0)`
        # beside this fix and crashed on exactly that input (BUG-D09).
        threshold = scene.get("pass_threshold")
        threshold = threshold if threshold is not None else 1.0
        if tests and not judged and not manifest["collection_only"]:
            # The suite ran, and none of this scene's covering tests has a result. That
            # is a defect, not an absence: skipping the scene let the run report pass
            # over a test whose real verdict may have been a failure (BUG-A01).
            findings.append(_finding(
                rule="BR-CT8", layer=3, severity="block", scene=scene_id,
                expected=f"a pass rate of at least {threshold:.2f}",
                actual=(
                    f"the suite ran, but none of the {len(tests)} covering test(s) "
                    f"has a result — an unrun test is not a pass"
                ),
            ))
        elif judged:
            passed = sum(1 for outcome in judged if outcome in _PASSING_OUTCOMES)
            rate = passed / len(judged)
            if rate < threshold:
                findings.append(_finding(
                    rule="BR-CT8", layer=3, severity="block", scene=scene_id,
                    expected=f"a pass rate of at least {threshold:.2f}",
                    actual=(
                        f"{passed}/{len(judged)} covering tests passed "
                        f"({rate:.2f}) — a skip is not a pass"
                    ),
                ))

    return findings, unknown, outcome_results


# ─── The run ────────────────────────────────────────────────────────────────

def check(plan: dict, manifest: Union[str, bytes, dict]) -> dict:
    """Run Layers 0-3 and return the conformance report.

    Pure and deterministic. Raises `ManifestError` for a Layer 0/1 rejection rather
    than returning a finding: a run against an unusable manifest has nothing to report
    *about the spec*, and reporting one would imply the comparison happened.
    """
    parsed = parse_manifest(manifest)  # Layers 0 and 1

    plan_scenes = {
        t["scene"]: t for t in plan.get("tests") or []
        if t.get("status") not in _UNTESTABLE_STATUSES
    }

    layers_run = [0, 1, 2]
    findings = _layer_2(plan_scenes, parsed)
    unknown: list[str] = []
    outcome_results: dict[str, dict[str, str]] = {}

    if not findings:
        layers_run.append(3)
        findings, unknown, outcome_results = _layer_3(plan_scenes, parsed)

    findings.sort(key=lambda f: (f["scene"], f["rule"], f["outcome_id"]))

    covered_scenes = {t["scene"] for t in parsed["tests"]} & set(plan_scenes)
    all_outcomes = {
        a["outcome_id"]
        for t in plan_scenes.values()
        for a in (t.get("assertions") or [])
        if a.get("traceable") and a.get("outcome_id")
    }
    asserted = {oid for t in parsed["tests"] for oid in t["asserts"]}

    blocking = [f for f in findings if f["severity"] == "block"]
    if blocking:
        result = "block"
    elif findings or unknown:
        result = "warn"
    else:
        result = "pass"

    return {
        "report_version": REPORT_VERSION,
        "universe": plan.get("universe", {}),
        "provenance": parsed["provenance"],
        "layers_run": layers_run,
        # Layer 4 is slice 4. Stated rather than omitted: an absent semantic layer must
        # not be read as a clean one (BR-CT7 ships with the layer it governs).
        "semantic_layer": "not-run",
        "collection_only": parsed["collection_only"],
        # A run-level claim. While any scene is conformance unknown, the run did not
        # answer pass/fail for all of it, and saying it did is what misleads (BUG-A01).
        "answered": (
            ["coverage"] if parsed["collection_only"] or unknown
            else ["coverage", "pass/fail"]
        ),
        "findings": findings,
        # Per-outcome verdicts, scene -> outcome_id -> pass|fail|skip|unknown. The
        # eval-writer records these; it must never re-derive them from findings.
        # BR-CT8 is a scene-level verdict computed over tests and carries no
        # outcome_id, so fanning it across every outcome manufactured per-outcome
        # evidence in a record that is immutable by design (BUG-05).
        "outcome_results": outcome_results,
        "conformance_unknown": sorted(unknown),
        "coverage": {
            "scenes":   {"covered": len(covered_scenes), "total": len(plan_scenes)},
            "outcomes": {"covered": len(all_outcomes & asserted),
                         "total": len(all_outcomes)},
        },
        "result": result,
    }


# ─── The closed loop: findings rendered to the next instruction ─────────────
#
# The instruction text is NEVER LLM-generated (`scene.conformance-gap-detected/o3`).
# The literature on spec-driven tooling is unambiguous: models comply with precise,
# falsifiable invariants, not with "follow the spec". A template preserves that
# precision; a generated paraphrase spends it.

_TEMPLATES = {
    "BR-CT2": (
        "Add a test covering {scene}. The manifest must carry an entry whose `scene` "
        "is `{scene}`. Every active scene in the spec has at least one covering test."
    ),
    "BR-CT3": (
        "Add an assertion carrying the outcome ID `{outcome_id}` to a test covering "
        "`{scene}`. Every expected outcome is load-bearing — there is no severity that "
        "exempts one."
    ),
    "BR-CT4": (
        "Add a negative test for `{scene}` and mark it `kind: adversarial`. The scene "
        "declares When It Goes Wrong cases that no covering test exercises."
    ),
    "BR-CT5": (
        "Extend a test covering `{scene}` to check the rule named in `expected`, and "
        "list it in that test's `nfr_checks`."
    ),
    "BR-CT8": (
        "Make the tests covering `{scene}` run and pass. {actual}; the scene declares "
        "{expected}."
    ),
}


def render_agent_instructions(report: dict, instructions: bool = True) -> str:
    """Render the report, optionally with each finding's templated next instruction.

    Pure function of the report. The same findings always render the same text, which
    is what "never LLM-generated" has to mean mechanically rather than as a promise.

    `instructions=False` is the human read: a person looking at their own repo already
    knows how to add a test and does not need to be told in imperative form. The
    instruction line exists for the generating harness, which does.
    """
    lines: list[str] = []
    lines.append(f"CONTINUITY REPORT: {report['result'].upper()}")
    universe = report.get("universe", {}).get("id") or report.get("universe", {}).get("name", "")
    if universe:
        lines.append(f"universe: {universe}")
    cov = report["coverage"]
    lines.append(
        f"coverage: {cov['scenes']['covered']}/{cov['scenes']['total']} scenes, "
        f"{cov['outcomes']['covered']}/{cov['outcomes']['total']} outcomes"
    )
    lines.append(f"layers run: {', '.join(str(n) for n in report['layers_run'])}"
                 f" (semantic layer: {report['semantic_layer']})")
    if report["collection_only"]:
        lines.append(
            "NOTE: collection-only manifest — this run answered coverage, not pass/fail."
        )
    if report["conformance_unknown"]:
        lines.append(
            "CONFORMANCE UNKNOWN (Layer 3 could not run, or an outcome has no result): "
            + ", ".join(report["conformance_unknown"])
        )

    if not report["findings"]:
        lines.append("")
        lines.append("No findings. Every active scene is covered and every outcome asserted.")
        return "\n".join(lines) + "\n"

    lines.append("")
    lines.append(f"{len(report['findings'])} finding(s):")
    for index, finding in enumerate(report["findings"], start=1):
        lines.append("")
        lines.append(
            f"{index}. [{finding['severity'].upper()}] {finding['rule']} "
            f"(layer {finding['layer']}) — {finding['scene']}"
            + (f" / {finding['outcome_id']}" if finding["outcome_id"] else "")
        )
        lines.append(f"   expected: {finding['expected']}")
        lines.append(f"   actual:   {finding['actual']}")
        if instructions:
            template = _TEMPLATES.get(finding["rule"], "{expected}")
            lines.append("   -> " + template.format(
                scene=finding["scene"],
                outcome_id=finding["outcome_id"],
                expected=finding["expected"],
                actual=finding["actual"],
            ))

    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Check an extracted test manifest against a Continuity test plan."
    )
    parser.add_argument("--plan", type=Path, required=True,
                        help="the test plan from continuity_plan.py")
    parser.add_argument("--manifest", type=Path, required=True,
                        help="the extracted manifest (see docs/CONTINUITY-MANIFEST.md)")
    parser.add_argument("--format", choices=("text", "json", "agent"), default="text",
                        help="text: human summary; json: the finding objects; "
                             "agent: findings rendered to their next instructions")
    args = parser.parse_args()

    plan = json.loads(args.plan.read_text(encoding="utf-8"))
    try:
        report = check(plan, args.manifest.read_text(encoding="utf-8"))
    except ManifestError as exc:
        print(f"REFUSED: {exc}", file=sys.stderr)
        raise SystemExit(2)

    if args.format == "json":
        sys.stdout.write(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    else:
        sys.stdout.write(render_agent_instructions(
            report, instructions=args.format == "agent"))

    # A blocking finding fails the run; a warn does not. Deterministic findings block,
    # semantic findings warn, and an inform never colours the result (ADR 0003).
    raise SystemExit(1 if report["result"] == "block" else 0)


if __name__ == "__main__":
    main()
