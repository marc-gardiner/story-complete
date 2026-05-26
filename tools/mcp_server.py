#!/usr/bin/env python3
"""
tools/mcp_server.py — Story Complete MCP server

Wraps validate.py, serialize.py, and nsm_context.py as MCP tools.

Local usage (stdio, no auth):
    python tools/mcp_server.py

Hosted usage (HTTP/SSE, configure via env):
    MCP_TRANSPORT=streamable-http MCP_HOST=0.0.0.0 MCP_PORT=8000 python tools/mcp_server.py
"""
from __future__ import annotations

import json
import os
import sys
import tempfile
from pathlib import Path
from typing import Optional

_TOOLS_DIR = Path(__file__).resolve().parent
_NSM_DIR = _TOOLS_DIR.parent / "nsm"
_ROOT = _TOOLS_DIR.parent

for _p in (_NSM_DIR, _TOOLS_DIR):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from mcp.server.fastmcp import FastMCP

import validate as _validate_mod  # type: ignore  (nsm/validate.py)
import serialize as _serialize_mod  # type: ignore  (tools/serialize.py)
import nsm_context as _context_mod  # type: ignore  (tools/nsm_context.py)

UNIVERSES_DIR = _ROOT / "universes"
NSM_DIR = _NSM_DIR

mcp = FastMCP("story-complete")


# ─── Tools ────────────────────────────────────────────────────────────────────


@mcp.tool()
def list_universes() -> str:
    """List all available universe names in the local repository."""
    names = sorted(d.name for d in UNIVERSES_DIR.iterdir() if d.is_dir())
    return json.dumps({"universes": names})


@mcp.tool()
def validate_universe(
    universe: str,
    as_of: Optional[str] = None,
    perspective: Optional[str] = None,
) -> str:
    """
    Run Pass 1–4 validation on a universe. Returns JSON with overall result,
    per-pass results, and a list of all issues (blocking errors, warnings,
    informational notices).

    Args:
        universe: Universe name (directory under universes/).
        as_of: Optional milestone name to filter nodes.
        perspective: Optional tag to scope nodes (requires scoped_overlay: true).
    """
    universe_dir = UNIVERSES_DIR / universe
    if not universe_dir.exists():
        return json.dumps({"error": f"Universe not found: {universe}"})

    from _node_io import load_nodes  # type: ignore
    nodes = load_nodes(universe_dir)
    if not nodes:
        return json.dumps({"error": f"No nodes found in universe: {universe}"})

    result = _validate_mod.validate_universe(nodes, as_of=as_of, perspective=perspective)
    overall = _validate_mod._overall(result)

    return json.dumps({
        "universe": universe,
        "overall": overall,
        "pass_1": result["pass_1_result"],
        "pass_2": result["pass_2_result"],
        "pass_3": result["pass_3_result"],
        "pass_4": result["pass_4_result"],
        "issues": [_validate_mod._issue_to_dict(i) for i in result["all_issues"]],
    }, indent=2)


@mcp.tool()
def serialize_universe(
    universe: str,
    slice_mode: Optional[str] = None,
    compact: bool = False,
) -> str:
    """
    Serialize a universe to JSON. Returns the full graph (nodes + edges) or
    a consumer-optimized slice.

    Args:
        universe: Universe name (directory under universes/).
        slice_mode: One of: architecture, ui, gherkin, stakeholder.
                    Omit for the full graph.
        compact: If true, emit compact JSON with no indentation.
    """
    universe_dir = UNIVERSES_DIR / universe
    if not universe_dir.exists():
        return json.dumps({"error": f"Universe not found: {universe}"})

    with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as f:
        tmp_path = Path(f.name)

    try:
        try:
            _serialize_mod.serialize_universe(
                universe_dir=universe_dir,
                universe_name=universe,
                compact=compact,
                output=tmp_path,
                slice_mode=slice_mode,
            )
        except SystemExit as exc:
            return json.dumps({"error": f"serialize_universe failed (exit {exc.code})"})
        return tmp_path.read_text(encoding="utf-8")
    finally:
        tmp_path.unlink(missing_ok=True)


@mcp.tool()
def export_context(
    universe: str,
    fmt: str = "md",
) -> str:
    """
    Export the NSM authoring context package for a universe. The output is
    sized for system-prompt injection and includes character state continuity,
    satisfiable world state, graph gaps, and schema quick reference.

    Args:
        universe: Universe name (directory under universes/).
        fmt: Output format — 'md' (default, markdown) or 'json'.
    """
    universe_dir = UNIVERSES_DIR / universe
    if not universe_dir.exists():
        return json.dumps({"error": f"Universe not found: {universe}"})

    ext = ".json" if fmt == "json" else ".md"
    with tempfile.NamedTemporaryFile(suffix=ext, delete=False) as f:
        tmp_path = Path(f.name)

    try:
        try:
            _context_mod.export_context(
                universe_dir=universe_dir,
                universe_name=universe,
                fmt=fmt,
                output=tmp_path,
            )
        except SystemExit as exc:
            return json.dumps({"error": f"export_context failed (exit {exc.code})"})
        return tmp_path.read_text(encoding="utf-8")
    finally:
        tmp_path.unlink(missing_ok=True)


@mcp.tool()
def get_schema(schema_file: str = "meta.schema.yaml") -> str:
    """
    Return the content of an NSM meta file. Defaults to meta.schema.yaml
    (node type definitions and required fields).

    Args:
        schema_file: Filename within nsm/ — e.g. meta.schema.yaml,
                     meta.connection-types.yaml, meta.reasoning-modules.yaml.
    """
    path = NSM_DIR / schema_file
    if not path.exists():
        return json.dumps({"error": f"Schema file not found: {schema_file}"})
    if not path.name.startswith("meta."):
        return json.dumps({"error": "Only meta.* files may be requested via get_schema."})
    return path.read_text(encoding="utf-8")


# ─── Entry point ──────────────────────────────────────────────────────────────

if __name__ == "__main__":
    transport = os.environ.get("MCP_TRANSPORT", "stdio")
    if transport == "stdio":
        mcp.run()
    else:
        mcp.run(
            transport=transport,
            host=os.environ.get("MCP_HOST", "127.0.0.1"),
            port=int(os.environ.get("MCP_PORT", "8000")),
        )
