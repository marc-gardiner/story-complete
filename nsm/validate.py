#!/usr/bin/env python3
# Copyright (c) 2026 Marc Gardiner. All rights reserved.
# Proprietary and confidential. See LICENSE in the project root.
"""
NSM Validator — Passes 1, 2, 3, 4 for Story Complete universes.

Usage:
    python nsm/validate.py                          # all universes
    python nsm/validate.py --universe three-pigs
    python nsm/validate.py --universe career-compass --as-of v1.1
    python nsm/validate.py --test                   # run regression fixture suite

This module is the orchestrator and CLI entry point. The validation logic
lives in six internal modules (leading underscore) in this directory:
    _node_io.py   — NodeFile/Issue dataclasses + markdown node parser
    _common.py    — schema constants, field helpers, YAML/genre/milestone utils
    _pass1.py     — Pass 1 (schema conformance)
    _pass2.py     — Pass 2 (reference resolution)
    _pass3.py     — Pass 3 (semantic graph)
    _pass4.py   — Pass 4 (universe fixture assertions)
"""

import sys as _sys
from pathlib import Path as _Path

_HERE = _Path(__file__).resolve().parent
if str(_HERE) not in _sys.path:
    _sys.path.insert(0, str(_HERE))

import argparse
import json
import sys
from collections import Counter
from pathlib import Path
from typing import Optional

try:
    import yaml
except ImportError:
    sys.exit("Error: PyYAML is required.  Install with:  pip install pyyaml")

from _node_io import NodeFile, Issue, parse_node, load_nodes
from _common import (
    apply_milestone_filter, _load_yaml_sections,
    _get_genre_profile, _load_genre_profiles, _load_check_override_keys,
)
from _pass1 import run_pass1
from _pass2 import run_pass2
from _pass3 import run_pass3
from _pass4 import run_pass_4 as run_pass4

# ─── Paths ───────────────────────────────────────────────────────────────────

REPO_ROOT          = Path(__file__).resolve().parent.parent
UNIVERSES_DIR = REPO_ROOT / "universes"
TEST_DIR           = Path(__file__).resolve().parent / "test"
NSM_DIR            = Path(__file__).resolve().parent


# ─── Validation runner ────────────────────────────────────────────────────────

def _result_from_issues(issues: list[Issue], skip: bool = False) -> str:
    if skip:
        return "skip"
    if any(i.severity == "block" for i in issues):
        return "fail"
    if any(i.severity in ("warn", "inform") for i in issues):
        return "warn"
    return "pass"


def validate_universe(
    nodes: dict[str, NodeFile],
    as_of: Optional[str] = None,
    depth: int = 1,
    perspective: Optional[str] = None,
) -> dict:
    """Run all passes and return a result dict."""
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

    # Apply perspective filter when the universe declares scoped_overlay support
    if perspective and scoped_overlay:
        nodes = {
            nid: n for nid, n in nodes.items()
            if nid == universe_node_id
            or perspective in (n.header.get("tags") or [])
        }

    p1 = run_pass1(nodes)
    p1_result = _result_from_issues(p1)

    skip_p2 = p1_result == "fail"
    p2 = [] if skip_p2 else run_pass2(nodes, p1, depth=depth)
    p2_result = _result_from_issues(p2, skip=skip_p2)

    # Pass 3 runs whenever Pass 2 did not fail. Stories whose scenes[] still
    # reference unauthored stub scenes are deferred per-story inside run_pass3
    # (not a universe-wide skip — clean stories are still validated).
    skip_p3 = p2_result in ("fail", "skip")
    p3 = [] if skip_p3 else run_pass3(
        nodes,
        genre_overrides=genre_overrides,
        genre_rule_ids=genre_rule_ids,
        coherence_model=coherence_model,
        genre=genre,
        universe_role=universe_role,
    )
    p3_result = _result_from_issues(p3, skip=skip_p3)

    # Pass 4 runs independently of Pass 3 — only needs Pass 2 to have passed
    skip_p4 = p2_result in ("fail", "skip")
    p4 = [] if skip_p4 else run_pass4(nodes)
    p4_result = _result_from_issues(p4, skip=skip_p4)

    all_issues = p1 + p2 + p3 + p4
    failures = [i for i in all_issues if i.severity == "block"]
    warnings = [i for i in all_issues if i.severity in ("warn", "inform")]

    return {
        "pass_1_result":   p1_result,
        "pass_2_result":   p2_result,
        "pass_3_result":   p3_result,
        "pass_4_result":   p4_result,
        "genre":           genre,
        "genre_overrides": genre_overrides,
        "scoped_overlay":  scoped_overlay,
        "universe_role":   universe_role,
        "failures":        failures,
        "warnings":        warnings,
        "all_issues":      all_issues,
    }


# ─── JSON output ─────────────────────────────────────────────────────────────

def _issue_to_dict(issue: Issue) -> dict:
    return {
        "node_id":  issue.node_id,
        "pass":     issue.pass_num,
        "field":    issue.field,
        "severity": issue.severity,
        "reason":   issue.reason,
    }


def _overall(result: dict) -> str:
    keys = ("pass_1_result", "pass_2_result", "pass_3_result", "pass_4_result")
    non_skip = [result.get(k, "pass") for k in keys if result.get(k, "pass") != "skip"]
    if "fail" in non_skip:
        return "fail"
    if "warn" in non_skip:
        return "warn"
    return "pass"


def _format_json(results: list[tuple[str, dict]], genre_report: bool = False) -> str:
    universes = []
    summary: dict[str, int] = {"total": 0, "pass": 0, "warn": 0, "fail": 0}
    for name, result in results:
        overall = _overall(result)
        entry: dict = {
            "name":     name,
            "genre":    result.get("genre", ""),
            "pass_1":   result["pass_1_result"],
            "pass_2":   result["pass_2_result"],
            "pass_3":   result["pass_3_result"],
            "pass_4":   result.get("pass_4_result", "pass"),
            "overall":  overall,
            "issues":   [_issue_to_dict(i) for i in result["all_issues"]],
        }
        if genre_report:
            entry["genre_report"] = _genre_report_json(
                result.get("genre", ""), result.get("genre_overrides", {})
            )
        universes.append(entry)
        summary["total"] += 1
        summary[overall] = summary.get(overall, 0) + 1
    return json.dumps({"universes": universes, "summary": summary},
                      indent=2, ensure_ascii=False)


# ─── Genre report ────────────────────────────────────────────────────────────

def _normalize_default(default_str: str) -> str:
    s = str(default_str or "").lower()
    if "blocking" in s:
        return "blocking"
    if "suppressed" in s:
        return "suppressed"
    return "warning"


def _genre_report_rows(genre: str, genre_overrides: dict) -> list[dict]:
    """Return one dict per check_override_key with default/override/effective/status."""
    keys = _load_check_override_keys()
    rows = []
    for key, meta in keys.items():
        default_norm = _normalize_default(meta.get("default", "warning"))
        override_raw = genre_overrides.get(key)
        effective_raw = override_raw if override_raw else default_norm
        if effective_raw == "blocking":
            effective, status = "block", "active"
        elif effective_raw == "warning":
            effective, status = "warn", "active"
        else:
            effective, status = None, "suppressed"
        rows.append({
            "check":    key,
            "default":  default_norm,
            "override": override_raw,
            "effective": effective,
            "status":   status,
        })
    return rows


def _print_genre_report(genre: str, genre_overrides: dict) -> None:
    rows = _genre_report_rows(genre, genre_overrides)
    label = genre or "(none)"
    width = 72
    print(f"\nGenre Report -- {label}")
    print("-" * width)
    print(f"  {'Check':<33} {'Default':<12} {'Override':<12} {'Effective':<10} Status")
    print("  " + "-" * (width - 2))
    for r in rows:
        override_disp  = r["override"] or "-"
        effective_disp = r["effective"] or "-"
        status_disp    = f"[{r['status']}]"
        print(
            f"  {r['check']:<33} {r['default']:<12} {override_disp:<12} "
            f"{effective_disp:<10} {status_disp}"
        )
    print("-" * width)


def _genre_report_json(genre: str, genre_overrides: dict) -> list[dict]:
    rows = _genre_report_rows(genre, genre_overrides)
    return [
        {
            "check":     r["check"],
            "default":   r["default"],
            "override":  r["override"],
            "effective": r["effective"],
            "status":    r["status"],
        }
        for r in rows
    ]


# ─── Pretty-print output ──────────────────────────────────────────────────────

_SEVERITY_LABEL = {
    "block":  "[BLOCK]",
    "warn":   " [WARN]",
    "inform": " [INFO]",
}

_RESULT_COLOUR = {
    "pass": "\033[32mPASS\033[0m",
    "warn": "\033[33mWARN\033[0m",
    "fail": "\033[31mFAIL\033[0m",
    "skip": "\033[90mSKIP\033[0m",
}


def _print_result(result: dict, name: str = "") -> None:
    if name:
        print(f"\n{'='*60}")
        print(f"  Universe: {name}")
        genre = result.get("genre")
        if genre:
            print(f"  Genre:         {genre}")
        print(f"{'='*60}")

    passes = [
        (1,  "Schema Conformance",             "pass_1_result"),
        (2,  "Reference Resolution",           "pass_2_result"),
        (3,  "Semantic Graph",                 "pass_3_result"),
        (4,  "Universe Assertions",          "pass_4_result"),
    ]
    for pass_num, pass_label, result_key in passes:
        pass_result = result.get(result_key, "pass")
        pass_issues = [i for i in result["all_issues"] if i.pass_num == pass_num]

        print(f"\n--- Pass {pass_num}: {pass_label} ---")
        for issue in pass_issues:
            label = _SEVERITY_LABEL.get(issue.severity, f"[{issue.severity.upper()}]")
            print(f"  {label}  {issue.node_id}  [{issue.field}]")
            print(f"           {issue.reason}")
        colour = _RESULT_COLOUR.get(pass_result, pass_result.upper())
        print(f"Pass {pass_num}: {colour}")

    all_results = [result.get(k, "pass") for _, _, k in passes]
    non_skip = [r for r in all_results if r != "skip"]
    overall = "fail" if "fail" in non_skip else \
              "warn" if "warn" in non_skip else "pass"
    colour = _RESULT_COLOUR.get(overall, overall.upper())
    print(f"\nOverall: {colour}")


# ─── Test mode ────────────────────────────────────────────────────────────────

def _issue_key(item: dict) -> tuple:
    return (item.get("node_id", ""), item.get("pass", 0),
            item.get("field", ""), item.get("severity", ""))


def _run_fixture(fixture_dir: Path) -> tuple[bool, list[str]]:
    """
    Run validation against a single fixture. Returns (passed, list_of_diff_messages).
    """
    expected_path = fixture_dir / "expected.yaml"
    if not expected_path.exists():
        return False, [f"  Missing expected.yaml in {fixture_dir.name}"]

    with expected_path.open(encoding="utf-8") as f:
        expected = yaml.safe_load(f)

    # Enforce that the fixture declares the current schema version. A stale
    # schema_version means the fixture was authored against an older schema
    # and may no longer reflect current validation behaviour.
    exp_schema = expected.get("schema_version", "")
    if exp_schema:
        schema_meta = _load_yaml_sections(NSM_DIR / "meta.schema.yaml")
        current_schema = schema_meta.get("version", "")
        if current_schema and exp_schema != current_schema:
            return False, [
                f"  schema_version: fixture declares '{exp_schema}', "
                f"current schema is '{current_schema}' "
                f"— update schema_version in expected.yaml"
            ]

    # Determine which nodes to load
    universe_path = expected.get("universe_path")
    tag_filter = expected.get("tag_filter")

    if universe_path:
        # Resolve the path relative to the fixture directory
        resolved = (fixture_dir / universe_path).resolve()
        if resolved.exists():
            nodes = load_nodes(resolved, tag_filter)
        else:
            # Fallback: scan all universes/ for matching tag
            nodes = load_nodes(UNIVERSES_DIR, tag_filter)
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

    # Compare failures and warnings as multisets of (node_id, pass, field, severity)
    exp_failures = Counter(_issue_key(i) for i in (expected.get("failures") or []))
    exp_warnings = Counter(_issue_key(i) for i in (expected.get("warnings") or []))

    act_failures = Counter(
        (i.node_id, i.pass_num, i.field, i.severity) for i in actual["failures"]
    )
    act_warnings = Counter(
        (i.node_id, i.pass_num, i.field, i.severity) for i in actual["warnings"]
    )

    for key, count in exp_failures.items():
        if act_failures[key] < count:
            diffs.append(f"  Missing failure: {key}")
    for key, count in act_failures.items():
        if exp_failures[key] < count:
            diffs.append(f"  Unexpected failure: {key}")

    for key, count in exp_warnings.items():
        if act_warnings[key] < count:
            diffs.append(f"  Missing warning: {key}")
    for key, count in act_warnings.items():
        if exp_warnings[key] < count:
            diffs.append(f"  Unexpected warning: {key}")

    return (len(diffs) == 0), diffs


def run_test_mode() -> int:
    """Run all fixtures. Returns exit code (0=all pass, 1=some fail)."""
    fixtures = sorted(TEST_DIR.iterdir())
    fixtures = [f for f in fixtures if f.is_dir() and (f / "expected.yaml").exists()]

    passed = 0
    failed = 0

    print(f"Running {len(fixtures)} test fixtures...\n")
    for fixture_dir in fixtures:
        name = fixture_dir.name
        ok, diffs = _run_fixture(fixture_dir)
        if ok:
            print(f"  PASS  {name}")
            passed += 1
        else:
            print(f"  FAIL  {name}")
            for d in diffs:
                print(d)
            failed += 1

    print(f"\n{passed}/{passed + failed} fixtures passed.")
    if failed:
        print(f"{failed} fixture(s) failed.")
        return 1
    print("All fixtures passed.")
    return 0


# ─── Perspective compatibility check ─────────────────────────────────────────

def _check_perspective_compat(nodes: dict[str, NodeFile], perspective: Optional[str]) -> None:
    """Warn to stderr if --perspective is used on a universe without scoped_overlay."""
    if not perspective:
        return
    for node in nodes.values():
        if node.node_type == "universe":
            if not node.header.get("scoped_overlay"):
                print(
                    f"Warning: --perspective '{perspective}' has no effect — "
                    f"{node.node_id} does not declare scoped_overlay: true",
                    file=sys.stderr,
                )
            return


# ─── CLI ──────────────────────────────────────────────────────────────────────

def main() -> int:
    parser = argparse.ArgumentParser(
        description="NSM Validator — Pass 1/2/3/4 for Story Complete universes",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument(
        "--universe", "-c",
        metavar="NAME",
        help="Validate a single universe by name (e.g. three-pigs)",
    )
    parser.add_argument(
        "--path", "-p",
        metavar="PATH",
        help="Explicit path to a universe directory (overrides --universe lookup in universes/)",
    )
    parser.add_argument(
        "--test", "-t",
        action="store_true",
        help="Run the regression fixture suite in nsm/test/",
    )
    parser.add_argument(
        "--as-of",
        metavar="MILESTONE",
        help="Validate universe state at a specific milestone (e.g. v1.0)",
    )
    parser.add_argument(
        "--format",
        choices=["text", "json"],
        default="text",
        dest="fmt",
        help="Output format: text (default, coloured) or json (machine-readable)",
    )
    parser.add_argument(
        "--depth",
        type=int,
        choices=[1, 2, 3],
        default=1,
        metavar="{1,2,3}",
        help=(
            "Pass 2 context depth (default: 1). "
            "At depth 2, failure messages include which nodes reference the "
            "failing node. At depth 3, the full two-hop referencing chain is shown."
        ),
    )
    parser.add_argument(
        "--genre-report",
        action="store_true",
        dest="genre_report",
        help=(
            "Emit a table showing which checks are active, downgraded, or suppressed "
            "for this universe's genre profile. Requires --universe or --path."
        ),
    )
    parser.add_argument(
        "--perspective",
        metavar="TAG",
        help=(
            "Filter validation to nodes tagged with TAG plus the universe node. "
            "Only applies when the universe declares scoped_overlay: true. "
            "Requires --universe or --path."
        ),
    )
    args = parser.parse_args()

    if args.test:
        return run_test_mode()

    use_json = args.fmt == "json"

    perspective = getattr(args, "perspective", None)
    genre_report = getattr(args, "genre_report", False)

    if args.path:
        target = Path(args.path).resolve()
        if not target.is_dir():
            print(f"Error: path '{args.path}' is not a directory", file=sys.stderr)
            return 1
        name = args.universe or target.name
        nodes = load_nodes(target)
        _check_perspective_compat(nodes, perspective)
        result = validate_universe(nodes, as_of=args.as_of, depth=args.depth,
                                   perspective=perspective)
        if use_json:
            print(_format_json([(name, result)], genre_report=genre_report))
        else:
            if genre_report:
                _print_genre_report(result.get("genre", ""), result.get("genre_overrides", {}))
            _print_result(result, name=name)
        return 0 if _overall(result) != "fail" else 1

    if args.universe:
        target = UNIVERSES_DIR / args.universe
        if not target.exists():
            print(f"Error: universe '{args.universe}' not found "
                  f"in {UNIVERSES_DIR}", file=sys.stderr)
            return 1
        nodes = load_nodes(target)
        _check_perspective_compat(nodes, perspective)
        result = validate_universe(nodes, as_of=args.as_of, depth=args.depth,
                                   perspective=perspective)
        if use_json:
            print(_format_json([(args.universe, result)], genre_report=genre_report))
        else:
            if genre_report:
                _print_genre_report(result.get("genre", ""), result.get("genre_overrides", {}))
            _print_result(result, name=args.universe)
        return 0 if _overall(result) != "fail" else 1

    # No flags — validate all universes
    if genre_report or perspective:
        print("Error: --genre-report and --perspective require --universe or --path",
              file=sys.stderr)
        return 1

    if not UNIVERSES_DIR.exists():
        print(f"Error: universes directory not found at {UNIVERSES_DIR}",
              file=sys.stderr)
        return 1

    collected: list[tuple[str, dict]] = []
    overall_exit = 0
    for universe_dir in sorted(UNIVERSES_DIR.iterdir()):
        if not universe_dir.is_dir():
            continue
        nodes = load_nodes(universe_dir)
        if not nodes:
            continue
        result = validate_universe(nodes, as_of=args.as_of, depth=args.depth)
        if not use_json:
            _print_result(result, name=universe_dir.name)
        collected.append((universe_dir.name, result))
        if _overall(result) == "fail":
            overall_exit = 1

    if use_json:
        print(_format_json(collected))

    return overall_exit


if __name__ == "__main__":
    sys.exit(main())
