#!/usr/bin/env python3
"""
tools/serialize.py  —  Story Complete universe serializer

Reads all *.md nodes in a universe, parses JSON headers and full prose,
builds an explicit edge list, and writes a single {universe}.json file.

Usage:
    python tools/serialize.py --universe career-compass
    python tools/serialize.py --universe career-compass --output out.json
    python tools/serialize.py --universe career-compass --resolve-templates
    python tools/serialize.py --universe career-compass --compact
    python tools/serialize.py --universe career-compass --format jsonl
    python tools/serialize.py --list
"""
from __future__ import annotations

import argparse
import datetime
import json
import re
import sys
from pathlib import Path

_NSM_DIR = Path(__file__).resolve().parent.parent / "nsm"
if str(_NSM_DIR) not in sys.path:
    sys.path.insert(0, str(_NSM_DIR))
from _node_io import load_nodes, NodeFile  # type: ignore

ROOT = Path(__file__).resolve().parent.parent
UNIVERSES = ROOT / "universes"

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


def _resolve_templates(prose: str, self_header: dict, nodes: dict[str, NodeFile]) -> str:
    """Replace {{scope.field}} variables with values from referenced node headers."""
    scope_map: dict[str, dict | None] = {
        "self":              self_header,
        "primary_character": _get_header(self_header.get("primary_character"), nodes),
        "character":         _get_header(self_header.get("character"), nodes),
        "location":          _get_header(self_header.get("location"), nodes),
        "object":            _get_header(self_header.get("object"), nodes),
    }

    def replace(m: re.Match) -> str:
        parts = m.group(1).split(".")
        header = scope_map.get(parts[0])
        if not header:
            return m.group(0)
        val: object = header
        for key in parts[1:]:
            if isinstance(val, dict):
                val = val.get(key)
            elif isinstance(val, list):
                try:
                    val = val[int(key)]
                except (ValueError, IndexError):
                    return m.group(0)
            else:
                return m.group(0)
            if val is None:
                return m.group(0)
        return str(val)

    return _VAR_RE.sub(replace, prose)


def serialize_universe(
    universe_name: str,
    resolve_templates: bool = False,
    compact: bool = False,
    fmt: str = "json",
    output: Path | None = None,
) -> None:
    universe_dir = UNIVERSES / universe_name
    if not universe_dir.exists():
        print(f"Error: universe '{universe_name}' not found at {universe_dir}", file=sys.stderr)
        sys.exit(1)

    nodes = load_nodes(universe_dir)
    if not nodes:
        print(f"Error: no nodes found in {universe_dir}", file=sys.stderr)
        sys.exit(1)

    node_ids = set(nodes)

    seen_edges: set[tuple] = set()
    edges: list[dict] = []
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
        "node_count": len(nodes),
        "edge_count": len(edges),
        "schema_version": "1.4",
        "generated_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    }
    if universe_node:
        universe_meta["id"] = universe_node.node_id
        universe_meta["genre"] = universe_node.header.get("genre", "")

    serialized_nodes: list[dict] = []
    for nid, node in sorted(nodes.items()):
        prose = node.prose
        if resolve_templates:
            prose = _resolve_templates(prose, node.header, nodes)
        serialized_nodes.append({
            "id": nid,
            "type": node.node_type,
            "status": node.header.get("status", ""),
            "header": node.header,
            "prose": prose,
            "sections": _parse_sections(prose),
            "resolved_preconditions": _resolve_preconditions(node.header, nodes),
        })

    if fmt == "jsonl":
        text = "\n".join(json.dumps(n, ensure_ascii=False) for n in serialized_nodes) + "\n"
    else:
        data = {"universe": universe_meta, "nodes": serialized_nodes, "edges": edges}
        text = json.dumps(data, ensure_ascii=False, separators=(",", ":") if compact else None, indent=None if compact else 2)

    dest = output or (universe_dir / f"{universe_name}.json")
    dest.write_text(text, encoding="utf-8")
    try:
        json.loads(dest.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        print(f"ERROR: {dest} is not valid JSON: {exc}", file=sys.stderr)
        sys.exit(1)
    size_kb = len(text.encode("utf-8")) / 1024
    print(f"{universe_name}: {len(nodes)} nodes, {len(edges)} edges -> {dest} ({size_kb:.1f} KB) [JSON valid]")


def main() -> None:
    parser = argparse.ArgumentParser(description="Serialize a Story Complete universe to JSON.")
    parser.add_argument("--universe", "-u", default=None, help="Universe name (omit to serialize all)")
    parser.add_argument("--output", "-o", default=None, type=Path, help="Output file path")
    parser.add_argument("--resolve-templates", action="store_true", help="Resolve {{scope.field}} variables in prose")
    parser.add_argument("--compact", action="store_true", help="Compact JSON (no indentation)")
    parser.add_argument("--format", choices=["json", "jsonl"], default="json", dest="fmt")
    parser.add_argument("--list", action="store_true", help="List available universes and exit")
    args = parser.parse_args()

    if args.list:
        for d in sorted(UNIVERSES.iterdir()):
            if d.is_dir():
                print(d.name)
        return

    universes = [args.universe] if args.universe else [
        d.name for d in sorted(UNIVERSES.iterdir()) if d.is_dir()
    ]

    for name in universes:
        out = args.output
        if out and len(universes) > 1:
            out = out.with_stem(name)
        serialize_universe(
            name,
            resolve_templates=args.resolve_templates,
            compact=args.compact,
            fmt=args.fmt,
            output=out,
        )


if __name__ == "__main__":
    main()
