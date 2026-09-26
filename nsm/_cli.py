#!/usr/bin/env python3
# Copyright (c) 2026 Marc Gardiner. All rights reserved.
# SPDX-License-Identifier: LicenseRef-PolyForm-Internal-Use-1.0.0
# The engine is source-available for internal business use only.
# See LICENSE (engine) and docs/LICENSING.md (what each license covers).
"""
CLI layer for the NSM Validator.

Contains argument parsing, output formatting, pretty-printing, and the main()
entry point. Imports validate_universe and run_test_mode from validate.py;
validate.py's __main__ block calls main() here.
"""

from pathlib import Path as _Path
_HERE = _Path(__file__).resolve().parent

import argparse
import json
import sys
from pathlib import Path
from typing import Optional

import sys as _sys
_HERE = Path(__file__).resolve().parent
if str(_HERE) not in _sys.path:
    _sys.path.insert(0, str(_HERE))

from ._node_io import NodeFile, Issue, load_nodes
from ._common import _load_check_override_keys, MetaFileError, report_root_error
from ._version import version_string
from .validate import validate_universe, run_test_mode, UNIVERSES_DIR, UNIVERSES_DIR_ERROR


# ─── JSON output ─────────────────────────────────────────────────────────────

def _issue_to_dict(issue: Issue) -> dict:
    d = {
        "node_id":  issue.node_id,
        "pass":     issue.pass_num,
        "field":    issue.field,
        "severity": issue.severity,
        "reason":   issue.reason,
    }
    # Emitted only when the check declares one, so consumers can look the rule up in
    # the meta files. Omitted rather than blank for checks that carry no id yet.
    if issue.rule_id:
        d["rule_id"] = issue.rule_id
    return d


def _overall(result: dict) -> str:
    keys = ("pass_1_result", "pass_2_result", "pass_3_result", "pass_4_result")
    non_skip = [result.get(k, "pass") for k in keys if result.get(k, "pass") != "skip"]
    if "fail" in non_skip:
        return "fail"
    if "warn" in non_skip:
        return "warn"
    return "pass"


def _format_json(results: list[tuple[str, dict]], genre_report: bool = False,
                 telemetry_gaps_by_universe: dict | None = None) -> str:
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
        # Emitted only when a perspective was requested (BR-G21). A machine consumer
        # must be able to tell a scoped run from an unscoped one; on a run that asked
        # for no scoping there is nothing to say.
        if result.get("perspective_applied") is not None:
            entry["perspective_applied"] = result["perspective_applied"]
        if telemetry_gaps_by_universe and name in telemetry_gaps_by_universe:
            entry["telemetry_gaps"] = [
                {"scene": s, "outcome_id": o}
                for s, o in telemetry_gaps_by_universe[name]
            ]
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


def _gaps_map(name: str, nodes: dict) -> dict:
    from ._pass3_telemetry import telemetry_gaps
    scenes = {nid: n for nid, n in nodes.items() if n.node_type == "scene"}
    return {name: telemetry_gaps(scenes)}


def _print_telemetry_gaps(nodes: dict, result: dict) -> None:
    """Print the outcomes behind the coverage number, grouped by scene."""
    from ._pass3_telemetry import telemetry_gaps

    scenes = {nid: n for nid, n in nodes.items() if n.node_type == "scene"}
    gaps = telemetry_gaps(scenes)
    width = 72
    # Honour the genre gate: if observability is suppressed for this genre the run
    # reports no coverage number, so listing gaps would describe a check that is not
    # running. Say that instead (ADR 0008).
    override = (result.get("genre_overrides") or {}).get(
        "telemetry_binding_required", "suppressed")
    if override == "suppressed":
        print("=" * width)
        print("TELEMETRY GAPS")
        print("=" * width)
        print(f"  not applicable — genre '{result.get('genre') or '(none)'}' does not "
              f"require telemetry bindings")
        print(f"  ({len(gaps)} outcome(s) carry none; the check is suppressed for this genre)")
        print("=" * width)
        return
    print("\n" + "=" * width)
    print("TELEMETRY GAPS — outcomes with no telemetry binding")
    print("=" * width)
    if not gaps:
        print("  none — every structured outcome carries a telemetry binding")
        print("=" * width + "\n")
        return
    current = None
    for scene_id, outcome_id in gaps:
        if scene_id != current:
            print(f"\n  {scene_id}")
            current = scene_id
        print(f"    {outcome_id}")
    print(f"\n  {len(gaps)} unbound outcome(s) across {len({g[0] for g in gaps})} scene(s)")
    print("=" * width + "\n")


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


# ─── Perspective compatibility check ─────────────────────────────────────────

def _check_perspective_compat(nodes: dict[str, NodeFile],
                              perspective: Optional[str]) -> bool:
    """False when `--perspective` was asked for and cannot be honoured (BR-G21).

    This warned to stderr and carried on validating the **whole** universe. A warning
    is easy to miss in CI, and the run then answered a question nobody asked — the
    accepted-but-not-enforced input ADR 0002 is about. The caller refuses instead.

    The result object carries the same fact as `perspective_applied` for an embedder
    that calls `validate_universe()` directly and never sees this layer.
    """
    if not perspective:
        return True
    for node in nodes.values():
        if node.node_type == "universe":
            if not node.header.get("scoped_overlay"):
                print(
                    f"Error: --perspective '{perspective}' cannot be applied — "
                    f"{node.node_id} does not declare scoped_overlay: true. "
                    f"Validating the whole universe instead would answer a different "
                    f"question from the one asked.",
                    file=sys.stderr,
                )
                return False
            return True
    # No universe node: nothing declares scoped_overlay, so the filter cannot apply.
    print(
        f"Error: --perspective '{perspective}' cannot be applied — this node set "
        f"contains no universe node to declare scoped_overlay: true.",
        file=sys.stderr,
    )
    return False


# ─── BR-G19 — a run that validated nothing is not a pass ─────────────────────

def _refuse_empty(scope, what: str) -> Optional[int]:
    """Exit 2 when `scope` is empty, naming `what` was searched; None otherwise.

    One guard for every branch of _main that produces a verdict. The rule first landed
    on the all-universes branch alone, and `--universe X` / `--path X` over a directory
    holding no node files went on printing four green passes and `Overall: PASS`, exit
    0 — while action.yml runs the `--universe` form whenever a universe is named
    (BUG-A03). A second copy of the check is how that happened; a shared one is the fix.

    Exit 2, not 1: the engine cannot tell you anything trustworthy about a scope it
    never loaded, which is BR-G12's reservation for that code — a different answer from
    "this repo has a problem" (exit 1), and the caller needs to tell them apart.
    """
    if scope:
        return None
    print(f"Error: {what}.\n"
          "  Refusing to report success on a run that validated nothing — a "
          "validator that silently checks nothing is worse than no validator, "
          "because it is trusted (BR-G19).",
          file=sys.stderr)
    return 2


# ─── CLI entry point ──────────────────────────────────────────────────────────

def main() -> int:
    """Entry point. Turns an unreadable meta file into a one-line error (BR-G16).

    Exit 2 means the engine is misconfigured — the same code BR-G12 uses for a universe
    root that could not be resolved. Both are "the engine cannot tell you anything
    trustworthy about this repo", which is a different answer from "this repo has a
    problem" (exit 1), and the caller needs to be able to tell them apart.
    """
    try:
        return _main()
    except MetaFileError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2


def _main() -> int:
    parser = argparse.ArgumentParser(
        description="NSM Validator — Pass 1/2/3/4 for Story Complete universes",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    # The engine's guarantee is that your machine and the merge gate run identical
    # logic. Being unable to ask either which version is running makes that guarantee
    # unfalsifiable, so this is what makes the pin checkable rather than a convenience.
    parser.add_argument(
        "--version",
        action="version",
        version=version_string("nsm-validate"),
        help="Report the engine version and the schema version it enforces",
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
        "--telemetry-gaps",
        action="store_true",
        dest="telemetry_gaps",
        help=(
            "List every expected outcome with no telemetry binding. The validator "
            "reports coverage as one number; this is the detail behind it. "
            "Requires --universe or --path."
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
    show_gaps = getattr(args, "telemetry_gaps", False)

    if args.path:
        target = Path(args.path).resolve()
        if not target.is_dir():
            print(f"Error: path '{args.path}' is not a directory", file=sys.stderr)
            return 1
        name = args.universe or target.name
        nodes = load_nodes(target)
        refused = _refuse_empty(nodes, f"path '{args.path}' holds no node files")
        if refused is not None:
            return refused
        if not _check_perspective_compat(nodes, perspective):
            return 1
        result = validate_universe(nodes, as_of=args.as_of, depth=args.depth,
                                   perspective=perspective)
        if use_json:
            print(_format_json(
                [(name, result)], genre_report=genre_report,
                telemetry_gaps_by_universe=_gaps_map(name, nodes) if show_gaps else None))
        else:
            if genre_report:
                _print_genre_report(result.get("genre", ""), result.get("genre_overrides", {}))
            if show_gaps:
                _print_telemetry_gaps(nodes, result)
            _print_result(result, name=name)
        return 0 if _overall(result) != "fail" else 1

    # Past this point every branch needs a resolved universe root. If the repo declared
    # one we could not honour, stop here and say why (BR-G12) — never proceed to find
    # zero universes and report success. --path has already returned above, so an
    # explicit path still works in a repo with a broken config.
    report_root_error(UNIVERSES_DIR_ERROR)

    if args.universe:
        target = UNIVERSES_DIR / args.universe
        if not target.exists():
            print(f"Error: universe '{args.universe}' not found "
                  f"in {UNIVERSES_DIR}", file=sys.stderr)
            return 1
        nodes = load_nodes(target)
        refused = _refuse_empty(
            nodes, f"universe '{args.universe}' at {target} holds no node files")
        if refused is not None:
            return refused
        if not _check_perspective_compat(nodes, perspective):
            return 1
        result = validate_universe(nodes, as_of=args.as_of, depth=args.depth,
                                   perspective=perspective)
        if use_json:
            print(_format_json(
                [(args.universe, result)], genre_report=genre_report,
                telemetry_gaps_by_universe=_gaps_map(args.universe, nodes) if show_gaps else None))
        else:
            if genre_report:
                _print_genre_report(result.get("genre", ""), result.get("genre_overrides", {}))
            if show_gaps:
                _print_telemetry_gaps(nodes, result)
            _print_result(result, name=args.universe)
        return 0 if _overall(result) != "fail" else 1

    # No flags — validate all universes
    if genre_report or perspective or show_gaps:
        print("Error: --genre-report, --perspective and --telemetry-gaps "
              "require --universe or --path",
              file=sys.stderr)
        return 1

    if not UNIVERSES_DIR.exists():
        print(f"Error: universes directory not found at {UNIVERSES_DIR}",
              file=sys.stderr)
        return 1

    collected: list[tuple[str, dict]] = []
    hollow: list[str] = []
    overall_exit = 0
    for universe_dir in sorted(UNIVERSES_DIR.iterdir()):
        if not universe_dir.is_dir():
            continue
        nodes = load_nodes(universe_dir)
        if not nodes:
            # Named, never skipped in silence (BR-G19). A directory under the root
            # that holds no node files is a repository problem — the universe was
            # not committed, or the root points one level off — and the author can
            # only fix what they are told about.
            hollow.append(universe_dir.name)
            continue
        result = validate_universe(nodes, as_of=args.as_of, depth=args.depth)
        if not use_json:
            _print_result(result, name=universe_dir.name)
        collected.append((universe_dir.name, result))
        if _overall(result) == "fail":
            overall_exit = 1

    # BR-G19 — `UNIVERSES_DIR.exists()` is true of an EMPTY universes/, so the loop
    # above ran zero times and this function used to return 0 having printed nothing
    # at all. action.yml issues this exact command when no universe is named, which
    # made a required status check green over no nodes.
    detail = (f" ({len(hollow)} director{'y' if len(hollow) == 1 else 'ies'} "
              f"present but holding no node files: {', '.join(sorted(hollow))})"
              if hollow else "")
    refused = _refuse_empty(
        collected, f"no universe under {UNIVERSES_DIR} yielded any nodes{detail}")
    if refused is not None:
        return refused

    for name in sorted(hollow):
        print(f"Warning: {UNIVERSES_DIR / name} holds no node files — nothing in it "
              f"was validated (BR-G19)", file=sys.stderr)

    if use_json:
        print(_format_json(collected))

    return overall_exit
