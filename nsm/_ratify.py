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
import json
import subprocess
import sys
from pathlib import Path
from typing import Optional

from ._canonical import _JSON_BLOCK_RE, content_hash
from ._common import UniverseRootError, resolve_universes_dir
from ._node_io import parse_node
from ._version import version_string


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


def _find_node(root: Path, node_id: str) -> Optional[Path]:
    """Locate the node file declaring this id. Exact match only — signing the wrong
    node is worse than signing none, so there is no fuzzy lookup."""
    for md in sorted(root.rglob("*.md")):
        node = parse_node(md)
        if node is not None and not node.parse_error and node.node_id == node_id:
            return md
    return None


def _rewrite_header(raw: str, header: dict) -> str:
    """Replace the header fence contents with the re-serialized header, leaving
    every other byte of the file untouched. Key order is preserved (dicts keep
    insertion order); only the ratified entry changes. The hash is indifferent to
    header formatting — it parses and key-sorts — so this rewrite can never rot a
    signature; keeping the body byte-identical is what keeps the diff readable."""
    m = _JSON_BLOCK_RE.search(raw.replace("\r\n", "\n"))
    # The caller has already parsed this file successfully; m cannot be None here.
    norm = raw.replace("\r\n", "\n")
    serialized = json.dumps(header, indent=2, ensure_ascii=False)
    return norm[: m.start(1)] + serialized + norm[m.end(1):]


def sign(path: Path, by: str, on: str) -> str:
    """Write the ratified block. Returns the sha recorded.

    The sha is computed from the file as it stands — the canonicalization excludes
    `ratified` and `status`, so the hash of the file before signing equals the hash
    after the block is written. That property is asserted, not assumed: a failure
    here means the canonicalization contract is broken, and refusing to write is
    better than writing a signature that is stale at birth."""
    raw = path.read_text(encoding="utf-8")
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
    path.write_text(new_raw, encoding="utf-8", newline="\n")
    return sha


def unsign(path: Path) -> bool:
    """Remove the ratified block. Returns False when the node was not signed."""
    raw = path.read_text(encoding="utf-8")
    node = parse_node(path)
    if "ratified" not in node.header:
        return False
    header = dict(node.header)
    del header["ratified"]
    path.write_text(_rewrite_header(raw, header), encoding="utf-8", newline="\n")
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
        try:
            root = resolve_universes_dir()
        except UniverseRootError as exc:
            print(f"Error: {exc}", file=sys.stderr)
            return 2

    path = _find_node(root, args.node_id)
    if path is None:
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
    return 0


if __name__ == "__main__":
    sys.exit(main())
