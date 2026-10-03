#!/usr/bin/env python3
# Copyright (c) 2026 Marc Gardiner. All rights reserved.
# SPDX-License-Identifier: LicenseRef-PolyForm-Internal-Use-1.0.0
# The engine is source-available for internal business use only.
# See LICENSE (engine) and docs/LICENSING.md (what each license covers).
"""
NSM Validator — Passes 1, 2, 3, 4 for Story Complete universes.

Usage:
    python nsm/validate.py                          # all universes
    python nsm/validate.py --universe three-pigs
    python nsm/validate.py --universe career-compass --as-of v1.1
    python nsm/validate.py --test                   # run regression fixture suite

This module is the validation orchestrator. The CLI layer lives in _cli.py;
validation logic lives in six internal modules (leading underscore):
    _node_io.py   — NodeFile/Issue dataclasses + markdown node parser
    _common.py    — schema constants, field helpers, YAML/genre/milestone utils
    _pass1.py     — Pass 1 (schema conformance)
    _pass2.py     — Pass 2 (reference resolution)
    _pass3.py     — Pass 3 (semantic graph)
    _pass4.py     — Pass 4 (universe fixture assertions)
    _cli.py       — argument parsing, output formatting, main() entry point
"""

if __package__ in (None, ""):  # executed as a script: python nsm/validate.py
    # Re-enter through the package so relative imports work, then hand over.
    import runpy
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    runpy.run_module("nsm.validate", run_name="__main__")
    raise SystemExit(0)


import sys
from collections import Counter
from pathlib import Path
from typing import Optional

try:
    import yaml
except ImportError:
    sys.exit("Error: PyYAML is required.  Install with:  pip install pyyaml")

from ._node_io import NodeFile, Issue, parse_node, load_nodes
from ._common import (
    apply_milestone_filter, _load_yaml_sections,
    _get_genre_profile, _load_genre_profiles, resolve_universes_dir, UniverseRootError,
    try_resolve_root,
)
from ._pass1 import run_pass1
from ._pass2 import run_pass2
from ._pass3 import run_pass3
from ._pass4 import run_pass_4 as run_pass4

# ─── Paths ───────────────────────────────────────────────────────────────────

REPO_ROOT          = Path(__file__).resolve().parent.parent

# A misconfigured universes_root must surface as a one-line error from the command
# the author ran, not as an import-time traceback. Defer the failure: hold it here,
# and let the CLI report it (BR-G12). --path bypasses resolution entirely, so a
# broken config must not stop an explicit --path run from working.
UNIVERSES_DIR, UNIVERSES_DIR_ERROR = try_resolve_root()

TEST_DIR           = Path(__file__).resolve().parent / "test"
NSM_DIR            = Path(__file__).resolve().parent


# ─── Validation runner ────────────────────────────────────────────────────────
#
# Severity → result (BR-G14). Three severities, but only two of them colour the
# result: block yields fail, warn yields warn, and an inform yields nothing.
#
# An inform names an opportunity, not a defect — the SPIDR 1-dimension signal says
# "no action required" in its own text. Folding it into warn meant three-pigs
# reported WARN with zero warnings and zero blocks, and test.golden-three-pigs had
# that baked in as its expected contract. The problem was structural rather than
# incidental: universe_role self-model and test-fixture each emit their role INFORM
# by construction, so those universes could never report green, and the self-model
# reminder CLAUDE.md requires to stay was itself what kept the result yellow.
#
# A warn an author cannot clear is one they stop reading, and they stop reading the
# warns beside it too. Suppressing the advisory would cost the information; letting
# it colour the result cost the signal. Reporting it separately costs neither — it
# still prints as [INFO], it just no longer claims something needs doing.


def _result_from_issues(issues: list[Issue], skip: bool = False) -> str:
    if skip:
        return "skip"
    if any(i.severity == "block" for i in issues):
        return "fail"
    if any(i.severity == "warn" for i in issues):
        return "warn"
    return "pass"


# ─── Pass registry ────────────────────────────────────────────────────────────
#
# The ordered table of validation passes. Each entry declares its number, the
# result key it reports under, which earlier passes gate it (skip when any gate
# reports fail or skip), and how to invoke it against the loaded nodes plus the
# universe context (genre profile, depth) and the issues of earlier passes.
#
# This is the extension seam: a new pass — Continuity's deterministic
# conformance layers are the intended next occupant — registers a row here
# instead of forking the orchestrator. validate_universe knows how to run a
# table of passes; it no longer knows what the passes are.

_PASSES: tuple[tuple[int, str, tuple[int, ...], object], ...] = (
    (1, "pass_1_result", (),   lambda nodes, ctx, prior: run_pass1(nodes)),
    (2, "pass_2_result", (1,), lambda nodes, ctx, prior: run_pass2(
        nodes, prior[1], depth=ctx["depth"])),
    (3, "pass_3_result", (2,), lambda nodes, ctx, prior: run_pass3(
        nodes,
        genre_overrides=ctx["genre_overrides"],
        genre_rule_ids=ctx["genre_rule_ids"],
        coherence_model=ctx["coherence_model"],
        genre=ctx["genre"],
        universe_role=ctx["universe_role"],
    )),
    # Pass 4 gates on Pass 2, not Pass 3 — universe assertions only need
    # references to resolve, and a semantic warn must not hide an assertion result.
    (4, "pass_4_result", (2,), lambda nodes, ctx, prior: run_pass4(nodes)),
)


def validate_universe(
    nodes: dict[str, NodeFile],
    as_of: Optional[str] = None,
    depth: int = 1,
    perspective: Optional[str] = None,
) -> dict:
    """Run every registered pass in order and return a result dict."""
    if as_of:
        nodes = apply_milestone_filter(nodes, as_of)

    # Resolve genre profile, universe_role, and scoped_overlay from the universe node
    genre = ""
    genre_overrides: dict = {}
    genre_rule_ids: set = set()
    coherence_model: str = ""
    universe_role: str = ""
    scoped_overlay: bool = False
    universe_node_id: Optional[str] = None
    for node in nodes.values():
        if node.node_type == "universe":
            genre = node.header.get("genre", "")
            universe_role = node.header.get("universe_role", "")
            scoped_overlay = bool(node.header.get("scoped_overlay", False))
            universe_node_id = node.node_id
            if genre:
                profile = _get_genre_profile(genre)
                genre_overrides  = profile.get("check_overrides") or {}
                genre_rule_ids   = set(profile.get("genre_rules") or [])
                coherence_model  = profile.get("coherence_model", "")
            break

    # Apply the perspective filter when the universe declares scoped_overlay support,
    # and RECORD whether it was applied (BR-G21). This was `if perspective and
    # scoped_overlay:` with no else: a scoping request the universe could not honour
    # validated the whole universe and left no trace in the result, so a machine
    # consumer could not tell a scoped run from an unscoped one (BUG-22). `None` means
    # none was requested, which is a third state and not the same as one dropped.
    perspective_applied = None if not perspective else bool(scoped_overlay)
    if perspective and scoped_overlay:
        nodes = {
            nid: n for nid, n in nodes.items()
            if nid == universe_node_id
            or perspective in (n.header.get("tags") or [])
        }

    ctx = {
        "depth":           depth,
        "genre":           genre,
        "genre_overrides": genre_overrides,
        "genre_rule_ids":  genre_rule_ids,
        "coherence_model": coherence_model,
        "universe_role":   universe_role,
    }

    # Stories whose scenes[] still reference unauthored stub scenes are deferred
    # per-story inside run_pass3 (not a universe-wide skip — clean stories are
    # still validated). Skipping here is only ever whole-pass gating.
    prior: dict[int, list[Issue]] = {}
    results: dict[str, str] = {}
    all_issues: list[Issue] = []
    for num, key, gates, run in _PASSES:
        skipped = any(results[f"pass_{g}_result"] in ("fail", "skip") for g in gates)
        issues = [] if skipped else run(nodes, ctx, prior)
        prior[num] = issues
        results[key] = _result_from_issues(issues, skip=skipped)
        all_issues += issues

    failures = [i for i in all_issues if i.severity == "block"]
    warnings = [i for i in all_issues if i.severity == "warn"]
    informs  = [i for i in all_issues if i.severity == "inform"]

    return {
        **results,
        "genre":           genre,
        "genre_overrides": genre_overrides,
        "scoped_overlay":  scoped_overlay,
        # True/False when a perspective was requested, None when none was (BR-G21).
        "perspective_applied": perspective_applied,
        "universe_role":   universe_role,
        "failures":        failures,
        "warnings":        warnings,
        "informs":         informs,
        "all_issues":      all_issues,
    }


# ─── Test mode ────────────────────────────────────────────────────────────────

def _issue_key(item: dict) -> tuple:
    return (item.get("node_id", ""), item.get("pass", 0),
            item.get("field", ""), item.get("severity", ""))


_CORPUS_PIN: Optional[str] = None


def _corpus_schema_pin() -> str:
    """The corpus-wide schema pin (nsm/test/CORPUS.yaml). Cached; empty if absent."""
    global _CORPUS_PIN
    if _CORPUS_PIN is None:
        manifest = TEST_DIR / "CORPUS.yaml"
        pin = ""
        if manifest.is_file():
            with manifest.open(encoding="utf-8") as f:
                pin = str((yaml.safe_load(f) or {}).get("schema_version", ""))
        _CORPUS_PIN = pin
    return _CORPUS_PIN


def _corpus_size_problem(found: int) -> Optional[str]:
    """BR-G19. Does the fixture count on disk match the one CORPUS.yaml pins?

    `--test` globs for directories holding an `expected.yaml` and reports whatever it
    found, so a deleted fixture directory — or one whose `expected.yaml` was renamed —
    left the corpus smaller with nothing saying so (BUG-A18). Returns the message to
    fail with, or None when the count agrees. No manifest at all is the installed-engine
    case (the source repo's corpus was never shipped) and is not a problem; a manifest
    that exists but pins no count is damage to the gate and is.
    """
    manifest = TEST_DIR / "CORPUS.yaml"
    if not manifest.is_file():
        return None
    with manifest.open(encoding="utf-8") as f:
        pinned = (yaml.safe_load(f) or {}).get("fixture_count")
    if pinned is None:
        return ("nsm/test/CORPUS.yaml pins no fixture_count — the corpus can shrink "
                f"in silence ({found} fixtures found)")
    if pinned != found:
        return (f"nsm/test/CORPUS.yaml pins {pinned} fixtures but {found} were found "
                "— a fixture was added, deleted, or lost its expected.yaml. Update "
                "fixture_count in the same PR if the change is intended")
    return None


def _run_fixture(fixture_dir: Path) -> tuple[str, list[str]]:
    """
    Run validation against a single fixture.

    Returns (status, messages) where status is "pass", "fail", or "skip".

    A fixture skips when it names a reference universe that is not present. That
    happens when the engine is pip-installed without the source repo: the golden
    fixtures assert against universes/, which is content, not engine, and is not
    shipped in the package. Skipping is the honest answer — validating whatever
    universes/ happens to sit in the working directory would produce a pass or a
    fail that means nothing.

    A fixture *fails* when the source repo is present and its declared universe_path
    still does not resolve (BR-G15). Absent-because-not-shipped and
    absent-because-the-path-is-wrong look identical at the filesystem and are opposite
    problems, so they are told apart by asking whether the engine's own universes/ is
    here: if it is, the reference universes are here too, and a path that misses them
    is stale.
    """
    expected_path = fixture_dir / "expected.yaml"
    if not expected_path.exists():
        return "fail", [f"  Missing expected.yaml in {fixture_dir.name}"]

    with expected_path.open(encoding="utf-8") as f:
        expected = yaml.safe_load(f)

    # Enforce that the corpus is pinned to the current schema version. The pin
    # lives once in nsm/test/CORPUS.yaml — a schema bump updates one file, not 78.
    # A fixture that deliberately asserts old-schema behaviour may declare its own
    # schema_version in expected.yaml, which overrides the corpus pin and documents
    # itself by existing. A stale pin fails loudly, exactly as the per-fixture pins
    # used to, because a fixture authored against an older schema may no longer
    # reflect current validation behaviour.
    exp_schema = expected.get("schema_version", "") or _corpus_schema_pin()
    if exp_schema:
        schema_meta = _load_yaml_sections(NSM_DIR / "meta.schema.yaml")
        current_schema = schema_meta.get("version", "")
        if current_schema and exp_schema != current_schema:
            where = ("expected.yaml" if expected.get("schema_version")
                     else "nsm/test/CORPUS.yaml")
            return "fail", [
                f"  schema_version: corpus pin declares '{exp_schema}', "
                f"current schema is '{current_schema}' "
                f"— update schema_version in {where}"
            ]

    # Determine which nodes to load
    universe_path = expected.get("universe_path")
    tag_filter = expected.get("tag_filter")

    if universe_path:
        # Resolve the path relative to the fixture directory
        resolved = (fixture_dir / universe_path).resolve()
        if resolved.exists():
            nodes = load_nodes(resolved, tag_filter)
        elif (REPO_ROOT / "universes").is_dir():
            # The engine's own source repo is here, so the reference universes are here
            # — and the declared path still misses them. That is a stale fixture, not an
            # absent universe, and it has to be loud (BR-G15).
            #
            # This branch used to scan every universe for tag_filter instead, which is
            # what let test.golden-three-pigs point at app/ for months after app/ ceased
            # to exist. The scan quietly worked, so nothing ever reported the dead path —
            # and because universe.three-pigs carries no tags, the scan silently dropped
            # the universe node, running the fixture with no genre profile and no Pass 4
            # assertions. Three declared assertions were dead: violating one deliberately
            # still produced pass_4_result: pass.
            return "fail", [
                f"  universe_path '{universe_path}' does not resolve ({resolved})",
                "  The source repo's universes/ is present, so this is a stale path "
                "rather than a universe that was not shipped.",
            ]
        else:
            # The named universe is not here and nothing identifies its nodes. Do not
            # guess: scanning whatever universes/ is in the working directory would
            # validate different content against this fixture's expectations and
            # report a pass or fail that means nothing.
            nodes = {}

        if not nodes:
            return "skip", [
                f"  reference universe '{universe_path}' not available "
                f"— golden fixtures need the source repository"
            ]
    else:
        # Inline fixtures: load .md files from the fixture directory itself
        nodes = load_nodes(fixture_dir)

    as_of = expected.get("as_of")
    perspective = expected.get("perspective")
    actual = validate_universe(nodes, as_of=as_of, perspective=perspective)

    diffs: list[str] = []

    # Compare pass results
    for key in ("pass_1_result", "pass_2_result", "pass_3_result"):
        exp_val = str(expected.get(key, "")).strip()
        act_val = actual[key]
        if exp_val != act_val:
            diffs.append(f"  {key}: expected '{exp_val}', got '{act_val}'")

    # Compare Pass 4 only when the fixture declares it
    if "pass_4_result" in expected:
        exp_val = str(expected["pass_4_result"]).strip()
        act_val = actual.get("pass_4_result", "pass")
        if exp_val != act_val:
            diffs.append(f"  pass_4_result: expected '{exp_val}', got '{act_val}'")

    # Compare failures, warnings and informs as multisets of
    # (node_id, pass, field, severity).
    #
    # Informs are asserted as strictly as the other two (BR-G14). They no longer
    # colour the result, which is exactly why the fixture has to pin them: nothing
    # else would notice an inform that silently stopped being emitted, and several
    # are load-bearing — test.golden-story-complete asserts the self-model
    # maintenance reminder that CLAUDE.md requires to remain.
    exp_failures = Counter(_issue_key(i) for i in (expected.get("failures") or []))
    exp_warnings = Counter(_issue_key(i) for i in (expected.get("warnings") or []))
    exp_informs  = Counter(_issue_key(i) for i in (expected.get("informs") or []))

    act_failures = Counter(
        (i.node_id, i.pass_num, i.field, i.severity) for i in actual["failures"]
    )
    act_warnings = Counter(
        (i.node_id, i.pass_num, i.field, i.severity) for i in actual["warnings"]
    )
    act_informs = Counter(
        (i.node_id, i.pass_num, i.field, i.severity) for i in actual["informs"]
    )

    for label, exp, act in (
        ("failure", exp_failures, act_failures),
        ("warning", exp_warnings, act_warnings),
        ("inform",  exp_informs,  act_informs),
    ):
        for key, count in exp.items():
            if act[key] < count:
                diffs.append(f"  Missing {label}: {key}")
        for key, count in act.items():
            if exp[key] < count:
                diffs.append(f"  Unexpected {label}: {key}")

    return ("pass" if not diffs else "fail"), diffs


def _fixture_summary(passed: int, failed: int, skipped: int) -> list[str]:
    """The `--test` verdict, stating the scope it covered (BR-G19).

    Skips were excluded from the denominator and `"All fixtures passed."` printed
    unconditionally whenever nothing failed, so a run where every golden fixture
    skipped reported `94/94 … All fixtures passed` and exited 0 — while CLAUDE.md's
    pre-PR gate reads "all fixtures must pass" (BUG-23). Latent rather than active in
    this repo, because BR-G15 makes the skip path hard to reach here; it is the
    reporting layer of the same green-over-nothing class as BUG-04.

    A pure function so the wording is testable without arranging a corpus that skips.
    """
    total = passed + failed + skipped
    lines = [f"\n{passed}/{total} fixtures passed."]
    if skipped:
        lines.append(f"{skipped} fixture(s) skipped — reference universes not present.")
    if failed:
        lines.append(f"{failed} fixture(s) failed.")
        return lines
    # Only a run with nothing skipped may claim completeness.
    lines.append(
        "All fixtures passed."
        if not skipped
        else f"All {passed} fixture(s) that ran passed ({skipped} skipped, not run)."
    )
    return lines


def run_test_mode() -> int:
    """Run all fixtures, then verify BR ID coverage. Returns exit code (0=all pass, 1=some fail)."""
    from .check_rule_coverage import check_coverage

    fixtures = sorted(TEST_DIR.iterdir())
    fixtures = [f for f in fixtures if f.is_dir() and (f / "expected.yaml").exists()]

    passed = 0
    failed = 0
    skipped = 0

    problem = _corpus_size_problem(len(fixtures))
    if problem:
        print(f"FAIL  {problem}")
        return 1

    print(f"Running {len(fixtures)} test fixtures...\n")
    for fixture_dir in fixtures:
        name = fixture_dir.name
        status, diffs = _run_fixture(fixture_dir)
        if status == "pass":
            print(f"  PASS  {name}")
            passed += 1
        elif status == "skip":
            print(f"  SKIP  {name}")
            for d in diffs:
                print(d)
            skipped += 1
        else:
            print(f"  FAIL  {name}")
            for d in diffs:
                print(d)
            failed += 1

    for line in _fixture_summary(passed, failed, skipped):
        print(line)
    if failed:
        return 1

    # ── Business Rule Coverage Check ─────────────────────────────────────────
    # The coverage gate cross-checks the BR catalog against the fixture corpus,
    # both of which live in the source repo. It has nothing to say about an
    # installed engine, so it is skipped there rather than failed.
    print()
    catalog = REPO_ROOT / "docs" / "BUSINESS-RULES.md"
    if catalog.exists():
        cov_passed, cov_msgs = check_coverage(catalog, TEST_DIR, verbose=True)
        for msg in cov_msgs:
            print(msg)
        if not cov_passed:
            return 1
    else:
        print("[coverage] WARN: docs/BUSINESS-RULES.md not found — skipping BR coverage check.")

    return 0


if __name__ == "__main__":
    from . import _cli
    sys.exit(_cli.main())
