#!/usr/bin/env python3
# Copyright (c) 2026 Marc Gardiner. All rights reserved.
# SPDX-License-Identifier: LicenseRef-PolyForm-Internal-Use-1.0.0
"""
Refactor baseline — capture and diff the validator's complete output.

The refactor invariant (see .untracked/simplification-plan.md): a refactor PR must
produce byte-identical validator output on every universe. This helper makes that
checkable in two commands:

    python nsm/test/baseline.py capture          # writes .untracked/baseline/<name>.json
    python nsm/test/baseline.py diff             # re-runs and diffs; non-zero exit on drift

A diff that is not empty means the change was not a refactor — stop, and take it
through the doc-first sequence instead (CLAUDE.md § Development Workflow).
"""

import json
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
BASELINE_DIR = REPO_ROOT / ".untracked" / "baseline"
UNIVERSES = REPO_ROOT / "universes"


def _validator_json(universe_dir: Path) -> str:
    out = subprocess.run(
        [sys.executable, str(REPO_ROOT / "nsm" / "validate.py"),
         "--path", str(universe_dir), "--format", "json"],
        capture_output=True, text=True, cwd=REPO_ROOT,
    )
    return out.stdout


def capture() -> int:
    BASELINE_DIR.mkdir(parents=True, exist_ok=True)
    for u in sorted(UNIVERSES.iterdir()):
        if not u.is_dir():
            continue
        (BASELINE_DIR / f"{u.name}.json").write_text(
            _validator_json(u), encoding="utf-8")
        print(f"captured {u.name}")
    return 0


def diff() -> int:
    if not BASELINE_DIR.is_dir():
        print("no baseline captured — run: python nsm/test/baseline.py capture",
              file=sys.stderr)
        return 2
    drifted = []
    for u in sorted(UNIVERSES.iterdir()):
        if not u.is_dir():
            continue
        expected_path = BASELINE_DIR / f"{u.name}.json"
        if not expected_path.exists():
            drifted.append((u.name, "no baseline file"))
            continue
        actual = _validator_json(u)
        expected = expected_path.read_text(encoding="utf-8")
        if actual != expected:
            # Show which issues moved, not just "different".
            try:
                a = json.loads(actual)["universes"][0]["issues"]
                e = json.loads(expected)["universes"][0]["issues"]
                delta = len(a) - len(e)
                drifted.append((u.name, f"output differs (issue count {len(e)} -> {len(a)}, delta {delta:+d})"))
            except (json.JSONDecodeError, KeyError, IndexError):
                drifted.append((u.name, "output differs (unparseable)"))
        else:
            print(f"identical {u.name}")
    if drifted:
        print("\nBASELINE DRIFT — this change is not a refactor:", file=sys.stderr)
        for name, why in drifted:
            print(f"  {name}: {why}", file=sys.stderr)
        return 1
    print("\nall universes byte-identical to baseline")
    return 0


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "capture":
        sys.exit(capture())
    if cmd == "diff":
        sys.exit(diff())
    print(__doc__)
    sys.exit(2)
