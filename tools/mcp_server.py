#!/usr/bin/env python3
"""
tools/mcp_server.py — Story Complete MCP server

Wraps validate.py, serialize.py, and nsm_context.py as MCP tools.

Usage (stdio only):
    nsm-mcp                      # console script; needs the [mcp] extra
    python tools/mcp_server.py   # equivalent, from a clone

The console script is what a plugin's `.mcp.json` can name. An absolute path to this
file is machine-specific and cannot be distributed to anyone else.

**stdio is the only transport, and that is a security property, not a limitation.**
This server exposes `rename_node`, which writes to the author's disk, and three tools
that accept inline universe content. It has no authentication backend — so it must
never open a port. It previously would: the branch attached auth middleware only when
`SUPABASE_URL` happened to be set, which meant losing one variable from a deployment
config silently removed authentication from a publicly-bound server (BUG-18). The
Supabase backend is gone and the refusal is what replaced it, because a default that
is safe only when an unrelated environment variable is present is not a default.

The self-model already said so: `object.nsm-validator` — "There is no hosted service,
no API key, and no universe content transmitted anywhere."
"""

from __future__ import annotations

if __package__ in (None, ""):  # executed as a script: python tools/mcp_server.py
    # Re-enter through the package so relative imports work, then hand over.
    import runpy
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    runpy.run_module("tools.mcp_server", run_name="__main__")
    raise SystemExit(0)


import contextlib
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

# The MCP SDK is an optional extra, but `nsm-mcp` is installed unconditionally with
# the engine — so a base install reaches this import and fails here. Name the extra
# rather than leaving a bare ModuleNotFoundError: whoever runs `nsm-mcp` is the person
# least likely to know that `mcp` is a package they were meant to have.
try:
    from mcp.server.fastmcp import FastMCP
except ModuleNotFoundError as _exc:
    raise ModuleNotFoundError(
        "the MCP server needs the optional extra: pip install 'story-complete[mcp]'"
        f" (missing: {_exc.name})"
    ) from _exc

import nsm.validate as _validate_mod  # type: ignore  (nsm/validate.py)
import tools.serialize as _serialize_mod  # type: ignore  (tools/serialize.py)
import tools.nsm_context as _context_mod  # type: ignore  (tools/nsm_context.py)
from nsm._root import PathEscapeError, confine

UNIVERSES_DIR = _validate_mod.UNIVERSES_DIR
NSM_DIR = _NSM_DIR

mcp = FastMCP("story-complete")


# ─── Helpers ──────────────────────────────────────────────────────────────────

@contextlib.contextmanager
def _universe_dir(
    universe: Optional[str],
    universe_content: Optional[dict],
):
    """
    Resolve a universe directory for the duration of a tool call.

    By name:   yield the directory under universes/.
    By value:  write universe_content {rel_path: text} to a temp directory,
               yield that, then clean up.

    Every key of `universe_content` is caller-supplied and becomes a write
    destination, so every one is confined to the temp directory first (BUG-03).
    """
    if universe_content is not None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            for rel_path, content in universe_content.items():
                dest = confine(tmp_path, rel_path, what="universe_content path")
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_text(content, encoding="utf-8")
            yield tmp_path, universe or "(inline)"
    elif universe:
        # `universe` is caller-supplied too, and `UNIVERSES_DIR / universe` is the same
        # non-join as the one above: an absolute name, or `../../`, resolves to any
        # directory on disk, whose contents this tool then returns (BUG-30).
        local = confine(UNIVERSES_DIR, universe, what="universe name")
        if not local.exists():
            raise FileNotFoundError(f"Universe not found: {universe}")
        yield local, universe
    else:
        raise ValueError("Either 'universe' or 'universe_content' must be provided.")


# ─── Tools ────────────────────────────────────────────────────────────────────

@mcp.tool()
def list_universes() -> str:
    """List all available universe names in the local repository."""
    names = sorted(d.name for d in UNIVERSES_DIR.iterdir() if d.is_dir())
    return json.dumps({"universes": names})


@mcp.tool()
def validate_universe(
    universe: Optional[str] = None,
    universe_content: Optional[dict] = None,
    as_of: Optional[str] = None,
    perspective: Optional[str] = None,
) -> str:
    """
    Run Pass 1–4 validation on a universe. Returns JSON with overall result,
    per-pass results, and a list of all issues (blocking errors, warnings,
    informational notices).

    Provide either:
      universe: name of a local universe directory (local mode), or
      universe_content: dict mapping relative file paths to file contents
                        e.g. {"characters/character.hero.md": "...", ...}
                        (hosted/CI mode — full universe sent inline, all passes run)

    Args:
        universe: Universe name (directory under universes/).
        universe_content: Dict of {relative_path: file_content} for hosted/CI mode.
        as_of: Optional milestone name to filter nodes.
        perspective: Optional tag to scope nodes (requires scoped_overlay: true).
    """
    try:
        with _universe_dir(universe, universe_content) as (udir, uname):
            from nsm._node_io import load_nodes
            nodes = load_nodes(udir)
            if not nodes:
                return json.dumps({"error": f"No nodes found in universe: {uname}"})
            result = _validate_mod.validate_universe(nodes, as_of=as_of, perspective=perspective)
            overall = _validate_mod._overall(result)
            return json.dumps({
                "universe": uname,
                "overall": overall,
                "pass_1": result["pass_1_result"],
                "pass_2": result["pass_2_result"],
                "pass_3": result["pass_3_result"],
                "pass_4": result["pass_4_result"],
                "issues": [_validate_mod._issue_to_dict(i) for i in result["all_issues"]],
            }, indent=2)
    except (FileNotFoundError, ValueError) as exc:
        return json.dumps({"error": str(exc)})


@mcp.tool()
def serialize_universe(
    universe: Optional[str] = None,
    universe_content: Optional[dict] = None,
    slice_mode: Optional[str] = None,
    compact: bool = False,
) -> str:
    """
    Serialize a universe to JSON. Returns the full graph (nodes + edges) or
    a consumer-optimized slice.

    Provide either universe (local mode) or universe_content (hosted/CI mode).

    Args:
        universe: Universe name (directory under universes/).
        universe_content: Dict of {relative_path: file_content} for hosted/CI mode.
        slice_mode: One of: architecture, ui, gherkin, stakeholder. Omit for full graph.
        compact: If true, emit compact JSON with no indentation.
    """
    try:
        with _universe_dir(universe, universe_content) as (udir, uname):
            with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as f:
                out = Path(f.name)
            try:
                try:
                    _serialize_mod.serialize_universe(
                        universe_dir=udir,
                        universe_name=uname,
                        compact=compact,
                        output=out,
                        slice_mode=slice_mode,
                    )
                except SystemExit as exc:
                    return json.dumps({"error": f"serialize_universe failed (exit {exc.code})"})
                return out.read_text(encoding="utf-8")
            finally:
                out.unlink(missing_ok=True)
    except (FileNotFoundError, ValueError) as exc:
        return json.dumps({"error": str(exc)})


@mcp.tool()
def export_context(
    universe: Optional[str] = None,
    universe_content: Optional[dict] = None,
    fmt: str = "md",
) -> str:
    """
    Export the NSM authoring context package for a universe. The output is
    sized for system-prompt injection and includes character state continuity,
    satisfiable world state, graph gaps, and schema quick reference.

    Provide either universe (local mode) or universe_content (hosted/CI mode).

    Args:
        universe: Universe name (directory under universes/).
        universe_content: Dict of {relative_path: file_content} for hosted/CI mode.
        fmt: Output format — 'md' (default, markdown) or 'json'.
    """
    try:
        with _universe_dir(universe, universe_content) as (udir, uname):
            ext = ".json" if fmt == "json" else ".md"
            with tempfile.NamedTemporaryFile(suffix=ext, delete=False) as f:
                out = Path(f.name)
            try:
                try:
                    _context_mod.export_context(
                        universe_dir=udir,
                        universe_name=uname,
                        fmt=fmt,
                        output=out,
                    )
                except SystemExit as exc:
                    return json.dumps({"error": f"export_context failed (exit {exc.code})"})
                return out.read_text(encoding="utf-8")
            finally:
                out.unlink(missing_ok=True)
    except (FileNotFoundError, ValueError) as exc:
        return json.dumps({"error": str(exc)})


@mcp.tool()
def rename_node(
    old_id: str,
    new_id: str,
    universe: Optional[str] = None,
    dry_run: bool = True,
) -> str:
    """
    Rename a node and every reference to it, as one operation (BR-W1).

    The first tool on this server that WRITES. Renaming by hand means editing every
    file that references the node, with a Pass 2 failure waiting for the one you miss;
    this rewrites them together or not at all.

    Local mode only — it edits files in place, so there is no universe_content form.

    Defaults to dry_run=True. A write tool whose default is to write is one accidental
    call away from a change nobody asked for; call it once to see the plan, then again
    with dry_run=False.

    Two things it will not do, and reports instead:
      - re-sign. The rename invalidates any ratified signature on the node and on every
        node referencing it (BR-S19). Renewing those is a human decision.
      - rewrite prose. A node id in prose is documentation; blind replacement through
        free text corrupts sentences.

    Args:
        old_id: The node to rename, e.g. scene.first-match-encounter.
        new_id: Its new id. Must keep the same type prefix and be kebab-case.
        universe: Universe name (directory under the universes root). Defaults to
            whichever universe declares old_id.
        dry_run: When True (default) nothing is written; the plan is returned.
    """
    # Imported before the try: naming RenameError in an except clause that only
    # binds it inside the try turns an ImportError into a NameError.
    from nsm._common import resolve_universes_dir
    from nsm._rename import RenameError, rename_node as _rename, _universe_of

    try:
        root = resolve_universes_dir()
        # Confined for the same reason as everywhere else, and more urgently: this is
        # the one tool here that writes (BUG-30).
        udir = (confine(root, universe, what="universe name") if universe
                else _universe_of(root, old_id))
        if udir is None or not udir.is_dir():
            return json.dumps({"error": f"no universe under {root} declares '{old_id}'"})

        plan = _rename(udir, old_id, new_id, dry_run=dry_run)
        return json.dumps({
            "dry_run": dry_run,
            "universe": udir.name,
            "old_id": plan.old_id,
            "new_id": plan.new_id,
            "file": {"from": plan.old_path.name, "to": plan.new_path.name},
            "references_rewritten": plan.referencing,
            "reference_count": plan.reference_count,
            "ratified_signatures_invalidated": sorted(plan.invalidated_signatures),
            "prose_mentions_not_rewritten": plan.prose_mentions,
            "summary": plan.summary(),
        }, indent=2)
    except RenameError as exc:
        return json.dumps({"error": str(exc)})
    # PathEscapeError is a ValueError, so a refused name is reported as a tool error
    # rather than a traceback across the transport.
    except (FileNotFoundError, ValueError) as exc:
        return json.dumps({"error": str(exc)})


@mcp.tool()
def get_schema(schema_file: str = "meta.schema.yaml") -> str:
    """
    Return the content of an NSM meta file. Defaults to meta.schema.yaml
    (node type definitions and required fields).

    Args:
        schema_file: Filename within nsm/ — e.g. meta.schema.yaml,
                     meta.connection-types.yaml, meta.reasoning-modules.yaml.
    """
    # Membership in the known set, not a test on the name. `path.name.startswith("meta.")`
    # inspected only the basename, so `../../other/repo/meta.secrets.yaml` satisfied it
    # and an absolute path bypassed NSM_DIR entirely (BUG-19). The meta files are a
    # small, fixed, enumerable set — enumerate it and there is nothing left to bypass.
    served = {p.name: p for p in NSM_DIR.glob("meta.*.yaml")}
    path = served.get(schema_file)
    if path is None:
        return json.dumps({
            "error": f"Not an NSM meta file: {schema_file}",
            "available": sorted(served),
        })
    return path.read_text(encoding="utf-8")


# ─── Entry point ──────────────────────────────────────────────────────────────

def main() -> None:
    """Start the server on stdio.

    Both invocation paths land here: the `nsm-mcp` console script calls it directly,
    and `python tools/mcp_server.py` reaches it through the package re-entry at the
    top of this file, which preserves `__name__ == "__main__"`.

    A network transport is refused rather than served insecurely. See the module
    docstring: there is no authentication backend, and this surface can write.
    """
    transport = os.environ.get("MCP_TRANSPORT", "stdio")

    if transport != "stdio":
        print(
            f"Error: transport '{transport}' is not supported — nsm-mcp serves stdio only.\n"
            "  This server exposes tools that write to disk and accept inline universe\n"
            "  content, and it has no authentication backend. Binding a port would expose\n"
            "  them unauthenticated, so it refuses rather than doing it quietly (BUG-18).\n"
            "  Unset MCP_TRANSPORT to run on stdio.",
            file=sys.stderr,
        )
        raise SystemExit(2)

    mcp.run()


if __name__ == "__main__":
    main()
