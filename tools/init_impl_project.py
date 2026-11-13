#!/usr/bin/env python3
# Copyright (c) 2026 Marc Gardiner. All rights reserved.
# SPDX-License-Identifier: LicenseRef-PolyForm-Internal-Use-1.0.0
# The engine is source-available for internal business use only.
# See LICENSE (engine) and docs/LICENSING.md (what each license covers).
"""
tools/init_impl_project.py — set up an implementation project against a universe

One command in place of the manual steps in docs/SETUP.md § "Starting an
Implementation Project". It writes, under the output directory:

  story-spec/context.md     the authoring view (nsm_context export)
  story-spec/universe.json  every node and edge (serialize)
  CLAUDE.md                 templates/CLAUDE.md, only when the project has none

`story-spec/` is rewritten on every run (re-run it when the spec changes); an existing
CLAUDE.md is never overwritten. The tool runs no validator and makes no model call: it
composes the two existing exporters in-process.

Exit codes: 0 success; 1 unknown universe; 2 the universe root could not be resolved
(BR-G12). Both failures are detected before the first write.

Usage:
    python tools/init_impl_project.py --universe three-pigs --output path/to/impl-project
"""

from __future__ import annotations

if __package__ in (None, ""):  # executed as a script: python tools/init_impl_project.py
    # Re-enter through the package so relative imports work, then hand over.
    import runpy
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    runpy.run_module("tools.init_impl_project", run_name="__main__")
    raise SystemExit(0)


import argparse
import shutil
import sys
from pathlib import Path

from nsm._common import UniverseRootError, resolve_universes_dir  # type: ignore
from tools.nsm_context import export_context
from tools.serialize import serialize_universe

_TEMPLATE = Path(__file__).resolve().parent.parent / "templates" / "CLAUDE.md"


def init_project(universe_name: str, output_dir: Path) -> int:
    """Write the story-spec export and, when absent, CLAUDE.md under `output_dir`.

    Returns the process exit code. The root is resolved here, at call time, not taken
    from a module constant resolved at import from whatever directory was current then.
    """
    try:
        root = resolve_universes_dir()
    except UniverseRootError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

    universe_dir = root / universe_name
    # A universe is a direct child of the root. "", "." and "a/.." resolve to the root
    # itself (every universe merged into one export); "a/b" and "../x" leave the root.
    # Windows drops a trailing space or dot when it opens a path, so "three-pigs " passes
    # is_dir() and resolve() yet is not a folder the root lists; require the exact name too.
    listed = {p.name for p in root.iterdir() if p.is_dir()}
    if (universe_name not in listed
            or not universe_dir.is_dir()
            or universe_dir.resolve().parent != root.resolve()):
        print(f"Error: universe directory not found: {universe_dir}", file=sys.stderr)
        return 1

    # Only now is it safe to write. serialize_universe does not create its output's
    # parent directory, so this mkdir must run before it.
    spec_dir = output_dir / "story-spec"
    spec_dir.mkdir(parents=True, exist_ok=True)

    export_context(universe_dir, universe_name, fmt="md", output=spec_dir / "context.md")
    serialize_universe(universe_dir, universe_name, output=spec_dir / "universe.json")

    claude_md = output_dir / "CLAUDE.md"
    if claude_md.exists():
        print("CLAUDE.md exists, left unchanged")
    else:
        shutil.copyfile(_TEMPLATE, claude_md)
        print(f"CLAUDE.md written -> {claude_md}")
    return 0


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="init_impl_project",
        description="Set up an implementation project against a validated universe: "
                    "writes story-spec/context.md and story-spec/universe.json, and "
                    "installs CLAUDE.md when the project has none.",
    )
    parser.add_argument("--universe", required=True, help="Universe name under the universe root")
    parser.add_argument("--output", required=True, type=Path,
                        help="Implementation project directory (created if missing)")
    args = parser.parse_args()
    raise SystemExit(init_project(args.universe, args.output))


if __name__ == "__main__":
    main()
