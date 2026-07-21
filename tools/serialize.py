#!/usr/bin/env python3
"""
tools/serialize.py  —  Story Complete universe serializer

Reads all *.md nodes in a universe, parses JSON headers and full prose,
builds an explicit edge list, and writes a single {universe}.json file.

Usage:
    python tools/serialize.py --universe career-compass
    python tools/serialize.py --path .untracked/chronium --output out.json
    python tools/serialize.py --universe career-compass --resolve-templates
    python tools/serialize.py --universe career-compass --compact
    python tools/serialize.py --universe career-compass --format jsonl
    python tools/serialize.py --universe career-compass --slice architecture
    python tools/serialize.py --universe career-compass --slice ui
    python tools/serialize.py --universe career-compass --slice gherkin
    python tools/serialize.py --universe career-compass --slice stakeholder
    python tools/serialize.py --list

Slice modes emit a context-optimized subset of the universe for a specific
downstream consumer rather than the full graph:
    architecture  objects + rules + edges — service boundaries, NFR contracts
    ui            scenes + characters + locations — emotional states, outcomes, error states
    gherkin       scenes — preconditions, interactions, expected outcomes (Given/When/Then)
    stakeholder   stories + scenes — journey prose and success conditions
"""

from __future__ import annotations

if __package__ in (None, ""):  # executed as a script: python tools/serialize.py
    # Re-enter through the package so relative imports work, then hand over.
    import runpy
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    runpy.run_module("tools.serialize", run_name="__main__")
    raise SystemExit(0)


import argparse
import datetime
import json
import re
import sys
from pathlib import Path

_TOOLS_DIR = Path(__file__).resolve().parent
_NSM_DIR = _TOOLS_DIR.parent / "nsm"
for _p in (_NSM_DIR, _TOOLS_DIR):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from nsm._node_io import load_nodes, NodeFile  # type: ignore
from nsm._common import resolve_universes_dir  # type: ignore
from ._slices import SLICE_TYPES as _SLICE_TYPES, apply_slice as _apply_slice  # type: ignore

ROOT = Path(__file__).resolve().parent.parent
UNIVERSES = resolve_universes_dir()

_VAR_RE = re.compile(r"\{\{([^}]+)\}\}")
_SECTION_RE = re.compile(r"^##\s+(.+)$", re.MULTILINE)


def _parse_sections(prose: str) -> dict[str, str]:
    """Split prose into named sections keyed by normalised heading."""
    parts = _SECTION_RE.split(prose)
    sections: dict[str, str] = {}
    i = 1
    while i + 1 < len(parts):
        key = parts[i].strip().lower().replace(" ", "_")
        sections[key] = parts[i + 1].strip()
        i += 2
    return sections


def _build_edges(meta: dict, node_ids: set[str]) -> list[dict]:
    """Extract all directed edges from a node, filtered to known node IDs."""
    nid = meta["id"]
    raw: list[tuple[str, str, str]] = []

    def add(src: str, tgt: str, typ: str) -> None:
        if isinstance(src, str) and isinstance(tgt, str) and src and tgt:
            raw.append((src, tgt, typ))

    for field, etype in (
        ("primary_character", "primary_character"),
        ("location",          "set_in"),
        ("object",            "exercises"),
        ("character",         "involves"),
    ):
        val = meta.get(field)
        if val and isinstance(val, str):
            add(nid, val, etype)

    for sc in meta.get("secondary_characters", []):
        if isinstance(sc, str):
            add(nid, sc, "involves")

    for s in meta.get("scenes", []):
        if isinstance(s, str):
            add(nid, s, "contains")

    for src in meta.get("produced_by", []):
        if isinstance(src, str):
            add(src, nid, "produces")

    for pc in meta.get("preconditions", []):
        if isinstance(pc, dict) and pc.get("source"):
            add(pc["source"], nid, "precondition_for")

    for k, v in meta.get("connections", {}).items():
        vals = v if isinstance(v, list) else [v]
        for val in vals:
            if not isinstance(val, str) or not val:
                continue
            if k == "follows_from":
                add(val, nid, "leads_to")
            else:
                add(nid, val, k)

    seen: set[tuple] = set()
    edges: list[dict] = []
    for src, tgt, typ in raw:
        if src not in node_ids or tgt not in node_ids:
            continue
        key = (src, tgt, typ)
        if key not in seen:
            seen.add(key)
            edges.append({"source": src, "target": tgt, "type": typ})
    return edges


def _resolve_preconditions(header: dict, nodes: dict[str, NodeFile]) -> list[dict]:
    """Inline world_change or outcomes data into typed {source, outcome} preconditions.

    For scene. sources: resolves to the matching world_change entry dict.
    For object. sources: resolves to {id, description} from the outcomes map.
    Prose preconditions ({condition: ...}) pass through unchanged.
    Always included in serialized output; unresolvable references set resolved: null.
    """
    _norm = lambda s: str(s).replace("-", "_")
    result = []
    for p in (header.get("preconditions") or []):
        if not (isinstance(p, dict) and "source" in p and "outcome" in p):
            result.append(p)
            continue
        entry = dict(p)
        source, outcome = p["source"], p["outcome"]
        source_node = nodes.get(source)
        resolved = None
        if source_node is not None:
            if source.startswith("scene."):
                for wc in (source_node.header.get("world_change") or []):
                    if isinstance(wc, dict) and wc.get("id") == outcome:
                        resolved = wc
                        break
            elif source.startswith("object."):
                desc = (source_node.header.get("outcomes") or {}).get(_norm(outcome))
                if desc is not None:
                    resolved = {"id": outcome, "description": desc}
        entry["resolved"] = resolved
        result.append(entry)
    return result


def _get_header(nid: str | None, nodes: dict[str, NodeFile]) -> dict | None:
    if not nid:
        return None
    node = nodes.get(nid)
    return node.header if node else None


def resolve_variables(text: str, self_header: dict, headers_by_id: dict[str, dict]) -> str:
    """Replace `{{scope.field}}` per `nsm/meta.variable-injection.yaml`.

    All seven declared scopes are implemented. Three of them read the node's own
    header (`self`, `preconditions`, `connections`); three dereference a header field
    to another node (`character`/`primary_character`, `location`, `object`); and
    `secondary_characters` is the ID-chaining case — index the array to get a node ID,
    then read the remaining path on *that* node's header.

    Operates on plain header dicts rather than NodeFile objects so the serializer and
    Continuity's plan builder share one implementation. Two resolvers would drift, and
    a variable that resolves in the export but not in the test plan is the kind of
    divergence this repo treats as a defect.

    An unresolvable variable is left written as-is. Emptying it would produce prose
    that reads as complete and is not.
    """
    def deref(node_id: object) -> dict | None:
        return headers_by_id.get(node_id) if isinstance(node_id, str) else None

    scope_map: dict[str, object] = {
        "self":              self_header,
        "primary_character": deref(self_header.get("primary_character")),
        "character":         deref(self_header.get("character")
                                   or self_header.get("primary_character")),
        "location":          deref(self_header.get("location")),
        "object":            deref(self_header.get("object")),
        # Self-header scopes: the field name is the scope, so the remaining path
        # walks the value directly.
        "preconditions":     self_header.get("preconditions"),
        "connections":       self_header.get("connections"),
        "secondary_characters": self_header.get("secondary_characters"),
    }
    # ID-chaining: an indexed secondary character is a node ID to dereference.
    chained_scopes = {"secondary_characters"}

    def replace(m: re.Match) -> str:
        parts = m.group(1).split(".")
        scope = parts[0]
        if scope not in scope_map:
            return m.group(0)
        val: object = scope_map[scope]
        if val is None:
            return m.group(0)

        for i, key in enumerate(parts[1:]):
            if isinstance(val, dict):
                val = val.get(key)
            elif isinstance(val, list):
                try:
                    val = val[int(key)]
                except (ValueError, IndexError):
                    return m.group(0)
                # First index into a chained scope yields a node ID, not a value.
                if scope in chained_scopes and i == 0 and len(parts) > 2:
                    val = deref(val)
            else:
                return m.group(0)
            if val is None:
                return m.group(0)
        return str(val)

    return _VAR_RE.sub(replace, text)


def _resolve_templates(prose: str, self_header: dict, nodes: dict[str, NodeFile]) -> str:
    """Serializer-side adapter: NodeFile map -> header map."""
    return resolve_variables(
        prose, self_header, {nid: n.header for nid, n in nodes.items()}
    )




# ---------------------------------------------------------------------------
# Core serializer
# ---------------------------------------------------------------------------


def build_universe_payload(
    universe_dir: Path,
    universe_name: str,
    resolve_templates: bool = False,
    slice_mode: str | None = None,
) -> tuple[dict, list[dict], list[dict]]:
    """Build the serialized universe in memory: (universe_meta, nodes, edges).

    Extracted from `serialize_universe` so an in-process consumer can read the
    serialized form without a round trip through the filesystem. Continuity's
    generation mode depends on this: its self-model spec says it reads the
    serialized universe, never raw markdown, and this is that structure.

    Note `universe_meta["generated_at"]` is a wall-clock timestamp. Any consumer
    whose output must be deterministic has to drop it.
    """
    if not universe_dir.exists():
        print(f"Error: universe directory not found: {universe_dir}", file=sys.stderr)
        sys.exit(1)

    nodes = load_nodes(universe_dir)
    if not nodes:
        print(f"Error: no nodes found in {universe_dir}", file=sys.stderr)
        sys.exit(1)

    node_ids = set(nodes)
    active_nodes = nodes

    # Build edges across the full graph
    slice_def = _SLICE_TYPES.get(slice_mode) if slice_mode else None
    seen_edges: set[tuple] = set()
    edges: list[dict] = []
    if not slice_def or slice_def["include_edges"]:
        for node in nodes.values():
            for e in _build_edges(node.header, node_ids):
                key = (e["source"], e["target"], e["type"])
                if key not in seen_edges:
                    seen_edges.add(key)
                    edges.append(e)

    universe_node = next(
        (n for n in nodes.values() if n.node_type == "universe"), None
    )
    universe_meta: dict = {
        "name": universe_name,
        "edge_count": len(edges),
        "schema_version": "1.4",
        "generated_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    }
    if slice_mode:
        universe_meta["slice"] = slice_mode
    if universe_node:
        universe_meta["id"] = universe_node.node_id
        universe_meta["genre"] = universe_node.header.get("genre", "")

    serialized_nodes: list[dict] = []
    for nid, node in sorted(active_nodes.items()):
        prose = node.prose
        if resolve_templates:
            prose = _resolve_templates(prose, node.header, nodes)
        sections = _parse_sections(prose)

        if slice_def:
            sliced = _apply_slice(node.node_type, node.header, sections, slice_def)
            if sliced is None:
                continue
            serialized_nodes.append({
                "id": nid,
                "type": node.node_type,
                "status": node.header.get("status", ""),
                **sliced,
            })
        else:
            serialized_nodes.append({
                "id": nid,
                "type": node.node_type,
                "status": node.header.get("status", ""),
                "header": node.header,
                "prose": prose,
                "sections": sections,
                "resolved_preconditions": _resolve_preconditions(node.header, nodes),
            })

    universe_meta["node_count"] = len(serialized_nodes)
    return universe_meta, serialized_nodes, edges


def serialize_universe(
    universe_dir: Path,
    universe_name: str,
    resolve_templates: bool = False,
    compact: bool = False,
    fmt: str = "json",
    output: Path | None = None,
    slice_mode: str | None = None,
) -> None:
    universe_meta, serialized_nodes, edges = build_universe_payload(
        universe_dir, universe_name, resolve_templates, slice_mode
    )

    if fmt == "jsonl":
        text = "\n".join(json.dumps(n, ensure_ascii=False) for n in serialized_nodes) + "\n"
    else:
        data = {"universe": universe_meta, "nodes": serialized_nodes, "edges": edges}
        text = json.dumps(data, ensure_ascii=False, separators=(",", ":") if compact else None, indent=None if compact else 2)

    dest = output or (universe_dir / f"{universe_name}.json")
    dest.write_text(text, encoding="utf-8")

    # Read the file back and prove it parses — the output is the product, so a
    # serializer that cannot re-read its own output has not succeeded. JSONL is one
    # document per line, not one document: parsing the whole file as JSON reported
    # every correct JSONL export as corrupt and exited 1.
    written = dest.read_text(encoding="utf-8")
    units = written.splitlines() if fmt == "jsonl" else [written]
    for line_no, unit in enumerate(units, start=1):
        if not unit.strip():
            continue
        try:
            json.loads(unit)
        except json.JSONDecodeError as exc:
            where = f"{dest} line {line_no}" if fmt == "jsonl" else str(dest)
            print(f"ERROR: {where} is not valid JSON: {exc}", file=sys.stderr)
            sys.exit(1)

    n_serialized = len(serialized_nodes)
    size_kb = len(text.encode("utf-8")) / 1024
    mode_label = f" [slice: {slice_mode}, {n_serialized} nodes]" if slice_mode else ""
    print(f"{universe_name}: {n_serialized} nodes, {len(edges)} edges -> {dest} ({size_kb:.1f} KB) [JSON valid]{mode_label}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Serialize a Story Complete universe to JSON.")
    grp = parser.add_mutually_exclusive_group()
    grp.add_argument("--universe", "-u", default=None, help="Universe name under universes/")
    grp.add_argument("--path", "-p", default=None, type=Path,
                     help="Explicit path to a universe directory (overrides --universe lookup)")
    parser.add_argument("--output", "-o", default=None, type=Path, help="Output file path")
    parser.add_argument("--resolve-templates", action="store_true", help="Resolve {{scope.field}} variables in prose")
    parser.add_argument("--compact", action="store_true", help="Compact JSON (no indentation)")
    parser.add_argument("--format", choices=["json", "jsonl"], default="json", dest="fmt")
    parser.add_argument("--slice", default=None, choices=list(_SLICE_TYPES), dest="slice_mode",
                        metavar="TYPE", help="Emit a consumer-optimized subset: " + ", ".join(_SLICE_TYPES))
    parser.add_argument("--list", action="store_true", help="List available universes and exit")
    args = parser.parse_args()

    if args.list:
        for d in sorted(UNIVERSES.iterdir()):
            if d.is_dir():
                print(d.name)
        return

    # Explicit path takes priority; otherwise resolve by name under universes/
    if args.path:
        universe_dir = args.path.resolve()
        universe_name = universe_dir.name
        entries = [(universe_dir, universe_name)]
    elif args.universe:
        universe_dir = UNIVERSES / args.universe
        entries = [(universe_dir, args.universe)]
    else:
        entries = [
            (UNIVERSES / d.name, d.name)
            for d in sorted(UNIVERSES.iterdir()) if d.is_dir()
        ]

    for universe_dir, universe_name in entries:
        out = args.output
        if out and len(entries) > 1:
            out = out.with_stem(universe_name)
        serialize_universe(
            universe_dir=universe_dir,
            universe_name=universe_name,
            resolve_templates=args.resolve_templates,
            compact=args.compact,
            fmt=args.fmt,
            output=out,
            slice_mode=args.slice_mode,
        )


if __name__ == "__main__":
    main()
