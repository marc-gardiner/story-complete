#!/usr/bin/env python3
# Copyright (c) 2026 Marc Gardiner. All rights reserved.
# SPDX-License-Identifier: LicenseRef-PolyForm-Internal-Use-1.0.0
# The engine is source-available for internal business use only.
# See LICENSE (engine) and docs/LICENSING.md (what each license covers).
"""
nsm-ratify — record a human approval decision on a node.

    nsm-ratify <node-id>            sign: write ratified { by, on, sha } into the header
    nsm-ratify --unsign <node-id>   revoke: remove the ratified block

Signing is not authoring. The human reads the node and decides; the engine records
the decision and can later report that the record no longer matches (BR-S19, Pass 1).
The engine is the single signer — the sha is computed by nsm/_canonical.py, the same
module the validator's staleness check reads, so the record and the check cannot
drift apart by construction.

The command deliberately does NOT touch `status`. Approval is orthogonal to authoring
completeness; the presence of the block is the ratification state, and a universe
opts in one node at a time. An unsigned node is a fact, not a defect.

Ratification is DISABLED (2026-09-24; see _pass1.RATIFICATION_ENABLED). The command
still writes and removes the block, but the validator does not verify it, and every
signing run says so — a signature written with no notice that nothing will check it
would be the same accepted-but-not-enforced input the validator's own inform names.
"""

if __package__ in (None, ""):  # executed as a script: python nsm/_ratify.py
    # Re-enter through the package so relative imports work, then hand over.
    import runpy
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    runpy.run_module("nsm._ratify", run_name="__main__")
    raise SystemExit(0)


import argparse
import datetime
import subprocess
import sys
from pathlib import Path
from typing import Optional

from ._canonical import content_hash
from ._common import resolve_root_or_exit
from ._node_io import parse_node
from ._node_write import read_node, write_node
from ._node_write import rewrite_header as _rewrite_header
from ._pass1 import RATIFICATION_ENABLED
from ._version import version_string

_DISABLED_NOTICE = (
    "note: ratification is disabled (BR-S19) — the validator does not verify this "
    "signature, so editing the node later will not be reported"
)


def _default_by() -> str:
    """git user.name when available — the same identity the audit trail (git
    authorship) will record — otherwise the OS user."""
    try:
        out = subprocess.run(
            ["git", "config", "user.name"],
            capture_output=True, text=True, timeout=5, check=False,
        )
        name = out.stdout.strip()
        if name:
            return name
    except (OSError, subprocess.TimeoutExpired):
        pass
    import getpass
    try:
        return getpass.getuser()
    except OSError:
        return "unknown"


def _find_node_candidates(root: Path, node_id: str) -> list[Path]:
    """Every file under `root` declaring this id, in path order."""
    candidates = []
    for md in sorted(root.rglob("*.md")):
        node = parse_node(md)
        if node is not None and not node.parse_error and node.node_id == node_id:
            candidates.append(md)
    return candidates


def _find_node(root: Path, node_id: str) -> Optional[Path]:
    """Locate the node file declaring this id. Exact match only — signing the wrong
    node is worse than signing none, so there is no fuzzy lookup.

    Node ids are only guaranteed unique WITHIN one universe (the same reading
    nsm-rename's sibling write path takes with its own --universe flag) — a root
    holding several universes can legitimately have two files declare the same id.
    Refuses (returns None) rather than picking one when that happens (BUG-C26):
    signing whichever file sorts first with no indication a second candidate
    exists anywhere is exactly the "signing the wrong node" failure this function's
    docstring already says must never happen.
    """
    candidates = _find_node_candidates(root, node_id)
    if len(candidates) != 1:
        return None
    return candidates[0]


def sign(path: Path, by: str, on: str) -> str:
    """Write the ratified block. Returns the sha recorded.

    The sha is computed from the file as it stands — the canonicalization excludes
    `ratified` and `status`, so the hash of the file before signing equals the hash
    after the block is written. That property is asserted, not assumed: a failure
    here means the canonicalization contract is broken, and refusing to write is
    better than writing a signature that is stale at birth."""
    raw = read_node(path)
    sha = content_hash(raw)

    node = parse_node(path)
    header = dict(node.header)
    header["ratified"] = {"by": by, "on": on, "sha": sha}

    new_raw = _rewrite_header(raw, header)
    if content_hash(new_raw) != sha:
        raise RuntimeError(
            "canonicalization self-check failed: writing the ratified block changed "
            "the content hash — refusing to write a signature that is stale at birth"
        )
    # Bytes in, bytes out (BR-W3). This was `write_text(..., newline="\n")` over a
    # `read_text()` that had already flattened CRLF, so signing a Windows-authored
    # node rewrote every line of it — a one-line approval fact producing a whole-file
    # diff (BUG-06).
    write_node(path, new_raw)
    return sha


def unsign(path: Path) -> bool:
    """Remove the ratified block. Returns False when the node was not signed."""
    raw = read_node(path)
    node = parse_node(path)
    if "ratified" not in node.header:
        return False
    header = dict(node.header)
    del header["ratified"]
    write_node(path, _rewrite_header(raw, header))
    return True


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Record (or revoke) a human approval decision on a node — "
                    "ratified: { by, on, sha } (BR-S19)",
    )
    parser.add_argument("--version", action="version",
                        version=version_string("nsm-ratify"))
    parser.add_argument("node_id", metavar="NODE_ID",
                        help="the node to sign, e.g. object.booking")
    parser.add_argument("--by", default=None,
                        help="who approved the node (default: git user.name)")
    parser.add_argument("--on", default=None, metavar="DATE",
                        help="date of the decision, ISO 8601 (default: today)")
    parser.add_argument("--unsign", action="store_true",
                        help="revoke: remove the ratified block instead of writing one")
    parser.add_argument("--path", "-p", metavar="DIR", default=None,
                        help="explicit universe root (overrides resolution)")
    args = parser.parse_args()

    if args.path:
        root = Path(args.path).resolve()
        if not root.is_dir():
            print(f"Error: path '{args.path}' is not a directory", file=sys.stderr)
            return 1
    else:
        # Same resolution as every other entrypoint (BR-G12): a declared root that
        # does not resolve is exit 2, never a silent fallback.
        root = resolve_root_or_exit()

    path = _find_node(root, args.node_id)
    if path is None:
        candidates = _find_node_candidates(root, args.node_id)
        if len(candidates) > 1:
            print(f"Error: '{args.node_id}' is declared by {len(candidates)} files "
                  f"under {root} — node ids are only unique within one universe, "
                  f"and there is no way to tell which one you mean:",
                  file=sys.stderr)
            for c in candidates:
                print(f"  {c}", file=sys.stderr)
            print("Disambiguate by running from a root that resolves to a single "
                  "universe.", file=sys.stderr)
        else:
            print(f"Error: no node with id '{args.node_id}' found under {root}",
                  file=sys.stderr)
        return 1

    if args.unsign:
        if unsign(path):
            print(f"unsigned {args.node_id}  ({path})")
        else:
            print(f"{args.node_id} carries no ratified block — nothing to remove")
        return 0

    by = args.by or _default_by()
    on = args.on or datetime.date.today().isoformat()
    sha = sign(path, by, on)
    print(f"signed {args.node_id}  by {by}  on {on}")
    print(f"  sha {sha}")
    print(f"  ({path})")
    if not RATIFICATION_ENABLED:
        print(_DISABLED_NOTICE, file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
