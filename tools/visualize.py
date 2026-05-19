#!/usr/bin/env python3
"""
tools/visualize.py  —  Story Complete universe visualizer (v2)

Reads all *.md nodes in a universe, parses JSON front-matter,
builds a directed graph with a deterministic chronological layout,
and writes a self-contained interactive HTML file.

Usage:
    python tools/visualize.py
    python tools/visualize.py --universe curse-of-strahd
    python tools/visualize.py --universe career-compass --output out.html
    python tools/visualize.py --list
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import defaultdict, deque
from pathlib import Path

import sys as _sys
from pathlib import Path as _Path

_NSM_DIR = _Path(__file__).resolve().parent.parent / "nsm"
if str(_NSM_DIR) not in _sys.path:
    _sys.path.insert(0, str(_NSM_DIR))
from _node_io import parse_node

ROOT           = Path(__file__).resolve().parent.parent
UNIVERSES = ROOT / "universes"

# ── Layout constants ──────────────────────────────────────────────────────────
LEVEL_Y: dict[str, int] = {
    "universe": 100,
    "arc":           100,
    "story":         100,
    "character":     270,
    "scene":         460,
    "condition":     630,
    "location":      790,
    "object":        790,
    "rule":          950,
}

SCENE_FIRST = 500
SCENE_STEP  = 380

MIN_SEP: dict[str, int] = {
    "universe": 260,
    "arc":           260,
    "story":         240,
    "character":     175,
    "scene":         360,
    "condition":     200,
    "location":      215,
    "object":        245,
    "rule":          230,
}

# Narrative spine edge types (drawn with higher opacity and weight).
SPINE_TYPES = {"leads_to", "contains", "produces"}


# ── Parsing ───────────────────────────────────────────────────────────────────

def extract_label(meta: dict, prose: str) -> str:
    """Derive a short display label from the first heading, or fall back to the id slug."""
    h = re.search(r"^#+\s+(.+)$", prose, re.MULTILINE)
    if h:
        label = h.group(1).strip()
        if "{{" in label:
            return meta["id"].split(".")[-1].replace("-", " ").title()
        label = re.sub(
            r"^(Scene|Character|Location|Object|Story|Rule|Arc|Condition):\s*",
            "", label, flags=re.IGNORECASE,
        )
        return label
    return meta["id"].split(".")[-1].replace("-", " ").title()


def extract_description(prose: str) -> str:
    """Return the first plain paragraph from prose (300 chars max)."""
    for para in prose.split("\n\n"):
        para = para.strip()
        if not para or para.startswith("#") or para.startswith("```"):
            continue
        para = re.sub(r"\*\*(.+?)\*\*", r"\1", para)
        para = re.sub(r"\*(.+?)\*", r"\1", para)
        para = re.sub(r"`(.+?)`", r"\1", para)
        para = re.sub(r"\{\{.+?\}\}", "", para)
        return para[:300].strip()
    return ""


def build_edges(meta: dict, node_ids: set[str]) -> list[dict]:
    """
    Return all directed edges from this node, filtered to known node_ids.

    Sources:
      - top-level shorthand fields (primary_character, location, object, character, scenes)
      - secondary_characters list
      - condition.produced_by  → produces edges
      - scene.preconditions[].source  → precondition_for edges
      - connections block  (follows_from reversed to leads_to; all others as-is)
    """
    nid = meta["id"]
    raw: list[tuple[str, str, str]] = []

    def add(src: str, tgt: str, typ: str) -> None:
        if isinstance(src, str) and isinstance(tgt, str) and src and tgt:
            raw.append((src, tgt, typ))

    # Shorthand structural fields
    for field, etype in (
        ("primary_character", "primary_character"),
        ("location",          "set_in"),
        ("object",            "exercises"),
        ("character",         "involves"),   # story-level protagonist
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

    # Condition: the scenes that produce this condition
    for src in meta.get("produced_by", []):
        if isinstance(src, str):
            add(src, nid, "produces")

    # Scene: scene references in preconditions
    for pc in meta.get("preconditions", []):
        if isinstance(pc, dict) and pc.get("source"):
            add(pc["source"], nid, "precondition_for")

    # Explicit connections block
    for k, v in meta.get("connections", {}).items():
        vals = v if isinstance(v, list) else [v]
        for val in vals:
            if not isinstance(val, str) or not val:
                continue
            if k == "follows_from":
                add(val, nid, "leads_to")
            else:
                add(nid, val, k)

    # Filter to known nodes and deduplicate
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


def build_attrs(meta: dict) -> dict:
    """Scalar/list display attributes for the sidebar (structural graph fields excluded)."""
    SKIP = {
        "id", "type", "version", "connections",
        "primary_character", "secondary_characters",
        "location", "object", "character", "scenes",
        "produced_by", "preconditions", "world_change",
        "character_state", "character_state_after", "emotional_arc",
    }
    return {k: v for k, v in meta.items() if k not in SKIP}


# ── Layout ────────────────────────────────────────────────────────────────────

def topo_sort_scenes(scene_ids: set[str], edges: list[dict]) -> list[str]:
    """Kahn's algorithm over leads_to edges between scenes."""
    pred: dict[str, set[str]] = defaultdict(set)
    succ: dict[str, list[str]] = defaultdict(list)
    for e in edges:
        if e["type"] == "leads_to" and e["source"] in scene_ids and e["target"] in scene_ids:
            pred[e["target"]].add(e["source"])
            succ[e["source"]].append(e["target"])

    roots = sorted(sid for sid in scene_ids if not pred[sid])
    visited: set[str] = set()
    order: list[str] = []
    queue: deque[str] = deque(roots)
    while queue:
        nid = queue.popleft()
        if nid in visited:
            continue
        visited.add(nid)
        order.append(nid)
        for s in succ[nid]:
            if all(p in visited for p in pred[s]):
                queue.append(s)
    for sid in sorted(scene_ids):
        if sid not in visited:
            order.append(sid)
    return order


def spread_x(triples: list[tuple]) -> list[tuple]:
    """Push nodes right until no two adjacent nodes are closer than the
    larger of their two min-separations.

    `triples` is a list of (obj, x, min_sep). Nodes of different types may
    share the same Y band, so collision avoidance must run across the whole
    band, not per-type — otherwise an object and a location attached to the
    same scene land on the same point and overlap.
    """
    result: list[tuple] = []
    for obj, x, sep in sorted(triples, key=lambda t: t[1]):
        if result:
            prev_x, prev_sep = result[-1][1], result[-1][2]
            x = max(x, prev_x + max(sep, prev_sep))
        result.append((obj, x, sep))
    return result


def assign_positions(nodes: list[dict], edges: list[dict]) -> list[dict]:
    """Compute and attach x, y to every node dict (modifies in place)."""
    by_type: dict[str, list[dict]] = defaultdict(list)
    for n in nodes:
        by_type[n["type"]].append(n)

    # Scene spine — topological left-to-right
    scene_ids = {n["id"] for n in by_type["scene"]}
    scene_order = topo_sort_scenes(scene_ids, edges)
    scene_x: dict[str, float] = {
        sid: SCENE_FIRST + i * SCENE_STEP for i, sid in enumerate(scene_order)
    }
    for n in by_type["scene"]:
        n["x"] = round(scene_x[n["id"]])
        n["y"] = LEVEL_Y["scene"]

    scene_xs = list(scene_x.values())
    center = (min(scene_xs) + max(scene_xs)) / 2 if scene_xs else SCENE_FIRST

    def avg_scene_x(node_id: str) -> float:
        xs = (
            [scene_x[e["target"]] for e in edges if e["source"] == node_id and e["target"] in scene_x] +
            [scene_x[e["source"]] for e in edges if e["target"] == node_id and e["source"] in scene_x]
        )
        return sum(xs) / len(xs) if xs else center

    # Group every non-scene type into its Y band, then de-collide each band
    # as a single set so types sharing a row (e.g. location + object at the
    # same LEVEL_Y) cannot overlap.
    bands: dict[int, list[tuple]] = defaultdict(list)
    for typ in ("universe", "arc", "story", "character", "condition", "location", "object", "rule"):
        group = by_type[typ]
        if not group:
            continue
        y = LEVEL_Y.get(typ, 1050)
        sep = MIN_SEP.get(typ, 190)
        for n in group:
            bands[y].append((n, avg_scene_x(n["id"]), sep))

    for y, triples in bands.items():
        for n, x, _ in spread_x(triples):
            n["x"] = round(x)
            n["y"] = y

    return nodes


# ── Main ──────────────────────────────────────────────────────────────────────

_SECTION_RE = re.compile(r"^##\s+(.+)$", re.MULTILINE)


def _parse_sections(prose: str) -> dict[str, str]:
    parts = _SECTION_RE.split(prose)
    sections: dict[str, str] = {}
    i = 1
    while i + 1 < len(parts):
        key = parts[i].strip().lower().replace(" ", "_")
        sections[key] = parts[i + 1].strip()
        i += 2
    return sections


def _load_from_json(json_path: Path) -> tuple[list[dict], list[dict]]:
    """Load nodes and edges from a serialize.py JSON output file."""
    data = json.loads(json_path.read_text(encoding="utf-8"))
    edges = data.get("edges", [])
    nodes: list[dict] = []
    for n in data.get("nodes", []):
        header   = n.get("header", {})
        prose    = n.get("prose", "")
        sections = n.get("sections") or _parse_sections(prose)
        # Prefer resolved_preconditions (has inlined world_change data) when available
        preconditions = n.get("resolved_preconditions") or header.get("preconditions", [])
        nodes.append({
            "id":                    n["id"],
            "type":                  n["type"],
            "label":                 extract_label(header, prose),
            "description":           extract_description(prose),
            "attrs":                 build_attrs(header),
            "preconditions":         preconditions,
            "world_change":          header.get("world_change", []),
            "character_state":       header.get("character_state"),
            "character_state_after": header.get("character_state_after"),
            "emotional_arc":         header.get("emotional_arc", []),
            "sections":              sections,
        })
    return nodes, edges


def main() -> None:
    ap = argparse.ArgumentParser(description="Generate a universe HTML visualization.")
    ap.add_argument("--universe", "-c", default="three-pigs",
                    help="Universe folder name (default: three-pigs)")
    ap.add_argument("--path", "-p", default=None,
                    help="Explicit path to a universe directory (overrides --universe lookup in universes/)")
    ap.add_argument("--from-json", metavar="PATH", default=None,
                    help="Read nodes and edges from a serialize.py JSON output instead of markdown files")
    ap.add_argument("--output", "-o", default=None,
                    help="Output HTML path")
    ap.add_argument("--list", "-l", action="store_true",
                    help="List available universes and exit")
    args = ap.parse_args()

    if args.list:
        dirs = sorted(d.name for d in UNIVERSES.iterdir() if d.is_dir())
        for name in dirs:
            print(name)
        return

    if args.path:
        cdir = Path(args.path).resolve()
        if not args.universe or args.universe == "three-pigs":
            args.universe = cdir.name
    else:
        cdir = UNIVERSES / args.universe
    if not cdir.is_dir():
        print(f"Universe not found: {cdir}", file=sys.stderr)
        sys.exit(1)

    untracked = ROOT / ".untracked"
    untracked.mkdir(exist_ok=True)
    out_path = Path(args.output) if args.output else untracked / f"{args.universe}-universe.html"

    if args.from_json:
        nodes, edges = _load_from_json(Path(args.from_json))
    else:
        # Pass 1 — collect metadata and prose; build node_ids set
        raw: list[tuple[dict, str]] = []
        for md in sorted(cdir.rglob("*.md")):
            node = parse_node(md)
            if node and node.node_id and node.node_type:
                raw.append((node.header, node.prose))

        if not raw:
            print(f"No valid nodes in '{args.universe}'.", file=sys.stderr)
            sys.exit(1)

        node_ids = {meta["id"] for meta, _ in raw}

        # Pass 2 — build node dicts and edge list
        all_edges: list[dict] = []
        nodes = []
        for meta, prose in raw:
            node_edges = build_edges(meta, node_ids)
            all_edges.extend(node_edges)
            nodes.append({
                "id":                    meta["id"],
                "type":                  meta["type"],
                "label":                 extract_label(meta, prose),
                "description":           extract_description(prose),
                "attrs":                 build_attrs(meta),
                "preconditions":         meta.get("preconditions", []),
                "world_change":          meta.get("world_change", []),
                "character_state":       meta.get("character_state"),
                "character_state_after": meta.get("character_state_after"),
                "emotional_arc":         meta.get("emotional_arc", []),
                "sections":              {},
            })

        # Global edge deduplication
        seen: set[tuple] = set()
        edges = []
        for e in all_edges:
            key = (e["source"], e["target"], e["type"])
            if key not in seen:
                seen.add(key)
                edges.append(e)

    nodes = assign_positions(nodes, edges)

    canvas_w = max(n["x"] for n in nodes) + 360
    canvas_h = max(n["y"] for n in nodes) + 260

    html = _render_html(nodes, edges, args.universe, canvas_w, canvas_h)
    out_path.write_text(html, encoding="utf-8")
    print(f"Written: {out_path}  ({len(nodes)} nodes, {len(edges)} edges)")


# ── HTML template ─────────────────────────────────────────────────────────────
# Template lives in tools/visualize_template.html to keep this file navigable.
# Loaded once at module level; all replacements happen in _render_html().

_TEMPLATE_PATH = Path(__file__).resolve().parent / "visualize_template.html"
_HTML_TEMPLATE = _TEMPLATE_PATH.read_text(encoding="utf-8")



def _render_html(nodes: list, edges: list, tag: str, canvas_w: int, canvas_h: int) -> str:
    return (
        _HTML_TEMPLATE
        .replace("__TAG__", tag)
        .replace("__NODES_JSON__", json.dumps(nodes, indent=2, ensure_ascii=False))
        .replace("__EDGES_JSON__", json.dumps(edges, indent=2, ensure_ascii=False))
        .replace("__CANVAS_W__", str(canvas_w))
        .replace("__CANVAS_H__", str(canvas_h))
    )


if __name__ == "__main__":
    main()
