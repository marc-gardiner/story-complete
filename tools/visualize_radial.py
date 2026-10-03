#!/usr/bin/env python3
"""
tools/visualize_radial.py  —  Story Complete radial universe visualizer (v2 prototype)

Reads a serialize.py JSON output and writes a self-contained interactive HTML file
using concentric rings — one ring tier per node type hierarchy level.

Ring layout (centre outward):
    universe → arc → story → scene → character/condition → location/object/rule

Placement rules:
  - All nodes in a ring are equidistant (equal angular spacing).
  - First node of each ring is at 12 o'clock; sequence runs clockwise.
  - Scenes are ordered by dependency chain (topo-sort on leads_to edges).
  - Stories are ordered by the position of their earliest scene.
  - Arcs are ordered by the position of their earliest story.
  - Support nodes (character/condition/location/object/rule) are sorted by
    the circular mean of their connected scenes' angles.
  - Nodes are placed at the midpoint of their ring band, not on the boundary line.
  - Ring radii scale dynamically: each ring is sized so that its nodes have at
    least --min-arc pixels of arc-length between them. The canvas grows to fit.

Usage:
    python tools/serialize.py --universe career-compass --output career-compass.json
    python tools/visualize_radial.py career-compass.json
    python tools/visualize_radial.py career-compass.json --output out.html
    python tools/visualize_radial.py career-compass.json --min-arc 50
"""

from __future__ import annotations

if __package__ in (None, ""):  # executed as a script: python tools/visualize_radial.py
    # Re-enter through the package so relative imports work, then hand over.
    import runpy
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    runpy.run_module("tools.visualize_radial", run_name="__main__")
    raise SystemExit(0)


import argparse
import heapq
import json
import math
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

START_ANGLE = -math.pi / 2   # 12 o'clock; clockwise = increasing angle

INNER_SUPPORT = {"character", "condition"}
OUTER_SUPPORT = {"location", "object", "rule"}

# Fixed visual width of each ring band (px). Radii are computed dynamically;
# only the band thickness is fixed here.
_BAND_HALF_WIDTHS: dict[str, int] = {
    "arc":   60,
    "story": 68,
    "scene": 73,
    "inner": 55,
    "outer": 55,
}

_BAND_LABELS_COLORS = [
    ("arc",   "ARC",                      "#f97316"),
    ("story", "STORY",                    "#f78166"),
    ("scene", "SCENE",                    "#79c0ff"),
    ("inner", "CHARACTER · CONDITION",    "#56d364"),
    ("outer", "LOCATION · OBJECT · RULE", "#e3b341"),
]

_CANVAS_PADDING = 80  # px between outermost ring outer boundary and SVG edge

# Module-level geometry — overwritten by compute_band_geometry() before use.
CANVAS_SIZE     = 1400
CANVAS_CX       = 700
CANVAS_CY       = 700
BAND_META:       list[dict] = []
NODE_PLACEMENT_R: dict[str, int] = {}


def compute_band_geometry(node_counts: dict[str, int], min_arc_px: float) -> None:
    """Recompute and overwrite module-level geometry globals from node density."""
    global CANVAS_SIZE, CANVAS_CX, CANVAS_CY, BAND_META, NODE_PLACEMENT_R

    groups = ["arc", "story", "scene", "inner", "outer"]
    label_color = {g: (lbl, col) for g, lbl, col in _BAND_LABELS_COLORS}

    band_meta     = []
    placement_r   = {"universe": 0}
    current_outer = 0.0

    for group in groups:
        half = _BAND_HALF_WIDTHS[group]
        n    = node_counts.get(group, 0)
        # minimum midpoint radius so n nodes have min_arc_px spacing
        min_mid = (n * min_arc_px) / (2 * math.pi) if n > 0 else 0.0
        # midpoint must also clear the previous band
        mid   = max(min_mid, current_outer + half)
        inner = round(mid - half)
        if inner < current_outer:
            inner = round(current_outer)
            mid   = inner + half
        outer = round(mid + half)
        placement_r[group] = round((inner + outer) / 2)

        lbl, col = label_color[group]
        band_meta.append({"group": group, "inner": inner, "outer": outer,
                           "label": lbl, "color": col})
        current_outer = outer

    canvas_size = round((current_outer + _CANVAS_PADDING) * 2)
    cx = cy = canvas_size // 2

    CANVAS_SIZE      = canvas_size
    CANVAS_CX        = cx
    CANVAS_CY        = cy
    BAND_META        = band_meta
    NODE_PLACEMENT_R = placement_r


# ── Node display helpers ──────────────────────────────────────────────────────

def extract_label(meta: dict, prose: str) -> str:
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
    for para in prose.split("\n\n"):
        para = para.strip()
        if not para or para.startswith("#") or para.startswith("```"):
            continue
        para = re.sub(r"\*\*(.+?)\*\*", r"\1", para)
        para = re.sub(r"\*(.+?)\*",     r"\1", para)
        para = re.sub(r"`(.+?)`",        r"\1", para)
        para = re.sub(r"\{\{.+?\}\}",   "", para)
        return para[:300].strip()
    return ""


def build_attrs(meta: dict) -> dict:
    SKIP = {
        "id", "type", "version", "connections",
        "primary_character", "secondary_characters",
        "location", "object", "character", "scenes",
        "produced_by", "preconditions", "world_change",
        "character_state", "character_state_after", "emotional_arc",
    }
    return {k: v for k, v in meta.items() if k not in SKIP}


# ── Radial layout ─────────────────────────────────────────────────────────────

def _place(node: dict, angle: float, radius: int) -> None:
    node["angle"] = angle
    node["x"]     = round(CANVAS_CX + radius * math.cos(angle))
    node["y"]     = round(CANVAS_CY + radius * math.sin(angle))


def _equal_spacing(ordered_nodes: list[dict], radius: int) -> dict[str, float]:
    """Place nodes at equal angular intervals starting at 12 o'clock (clockwise).
    Returns {node_id: angle}."""
    n = len(ordered_nodes)
    angles: dict[str, float] = {}
    for i, node in enumerate(ordered_nodes):
        angle = START_ANGLE + 2 * math.pi * i / n if n else START_ANGLE
        _place(node, angle, radius)
        angles[node["id"]] = angle
    return angles


def _topo_sort(node_ids: set[str], edges: list[dict], edge_type: str,
               tie_break=None) -> list[str]:
    """Kahn's topological sort over edges of the given type within node_ids.

    Dependency order dominates. Among the nodes whose dependencies are all placed,
    `tie_break(node_id)` decides which goes next — so a caller can order the ring by
    something meaningful (a story's earliest scene) without that ordering ever
    overriding causality. Ties within the tie-break fall back to node ID, so the
    result is stable run to run. Unconnected nodes and cycle members are appended in
    the same order.

    **The edge type matters and is easy to get wrong.** `nsm/_graph.build_edges`
    normalises `follows_from` to its inverse `leads_to`, so no edge of type
    `follows_from` exists in any serialize payload. Asking for one here yielded zero
    edges, every node looked like a root, and the "topological" order silently
    degraded to alphabetical (BUG-02).
    """
    rank = tie_break or (lambda _nid: 0)

    pred: dict[str, set[str]] = defaultdict(set)
    succ: dict[str, list[str]] = defaultdict(list)
    for e in edges:
        if e["type"] == edge_type and e["source"] in node_ids and e["target"] in node_ids:
            pred[e["target"]].add(e["source"])
            succ[e["source"]].append(e["target"])

    # A heap rather than a FIFO queue: "the smallest ready node next" is a property of
    # the ordering, where "the earliest discovered ready node next" is an accident of
    # traversal that happens to be reproducible.
    ready: list[tuple] = [(rank(n), n) for n in node_ids if not pred[n]]
    heapq.heapify(ready)
    visited: set[str] = set()
    order: list[str] = []
    while ready:
        _, nid = heapq.heappop(ready)
        if nid in visited:
            continue
        visited.add(nid)
        order.append(nid)
        for s in succ[nid]:
            if s not in visited and all(p in visited for p in pred[s]):
                heapq.heappush(ready, (rank(s), s))
    # Append any nodes left out (cycles, disconnected), same ordering.
    order.extend(sorted((n for n in node_ids if n not in visited),
                        key=lambda n: (rank(n), n)))
    return order


def _normalize_angle(a: float) -> float:
    """Wrap angle to [START_ANGLE, START_ANGLE + 2π)."""
    span = 2 * math.pi
    a = (a - START_ANGLE) % span
    return a + START_ANGLE


def _circular_mean(angles: list[float]) -> float:
    if not angles:
        return START_ANGLE
    return math.atan2(
        sum(math.sin(a) for a in angles),
        sum(math.cos(a) for a in angles),
    )


def assign_radial_positions(nodes: list[dict], edges: list[dict]) -> list[dict]:
    """Compute and attach x, y, angle to every node dict (modifies in place)."""

    by_type:   dict[str, list[dict]] = defaultdict(list)
    node_type: dict[str, str]        = {}
    for n in nodes:
        by_type[n["type"]].append(n)
        node_type[n["id"]] = n["type"]

    # ── Build containment maps from edges ────────────────────────────────────
    story_to_scenes: dict[str, list[str]] = defaultdict(list)
    arc_to_stories:  dict[str, list[str]] = defaultdict(list)
    for e in edges:
        if e["type"] == "contains":
            s_t = node_type.get(e["source"])
            t_t = node_type.get(e["target"])
            if s_t == "story" and t_t == "scene":
                story_to_scenes[e["source"]].append(e["target"])
            elif s_t == "arc" and t_t == "story":
                arc_to_stories[e["source"]].append(e["target"])

    # ── Universe: dead centre ────────────────────────────────────────────────
    for n in by_type["universe"]:
        n["x"]     = CANVAS_CX
        n["y"]     = CANVAS_CY
        n["angle"] = START_ANGLE

    # ── Scenes: topo-sort by leads_to, equal spacing from 12 o'clock ─────────
    scene_ids       = {n["id"] for n in by_type["scene"]}
    scene_topo      = _topo_sort(scene_ids, edges, "leads_to")
    scene_id_to_node = {n["id"]: n for n in by_type["scene"]}

    scene_ordered_nodes = [scene_id_to_node[sid] for sid in scene_topo if sid in scene_id_to_node]
    scene_angles        = _equal_spacing(scene_ordered_nodes, NODE_PLACEMENT_R["scene"])

    # scene_index[id] = position in the topo order (used to sort stories)
    scene_index: dict[str, int] = {sid: i for i, sid in enumerate(scene_topo)}

    # ── Stories: ordered by earliest contained scene, equal spacing ───────────
    def _story_sort_key(story_id: str) -> int:
        scenes = story_to_scenes.get(story_id, [])
        return min((scene_index.get(s, 999999) for s in scenes), default=999999)

    story_ids        = {n["id"] for n in by_type["story"]}
    story_id_to_node = {n["id"]: n for n in by_type["story"]}

    # Primary: dependency order; tie-break within it: earliest contained scene.
    #
    # It said that and did the opposite. The topo sort ran on edge type
    # `follows_from`, which `build_edges` never emits — it normalises to the inverse
    # `leads_to` — so the sort saw zero edges, treated every story as a root, and
    # returned `sorted(story_ids)`. The outer `sorted(...)` was then the only ordering
    # that applied, which also made earliest-scene primary rather than the tie-break.
    # A story declaring `follows_from: [story.zulu]` was placed at 12 o'clock with the
    # story it depends on opposite it: the reverse of causal order (BUG-02).
    story_topo_sorted = _topo_sort(story_ids, edges, "leads_to",
                                   tie_break=_story_sort_key)

    story_ordered_nodes = [story_id_to_node[sid] for sid in story_topo_sorted if sid in story_id_to_node]
    story_angles        = _equal_spacing(story_ordered_nodes, NODE_PLACEMENT_R["story"])

    story_index: dict[str, int] = {sid: i for i, sid in enumerate(story_topo_sorted)}

    # ── Arcs: ordered by earliest contained story, equal spacing ─────────────
    def _arc_sort_key(arc_id: str) -> int:
        stories = arc_to_stories.get(arc_id, [])
        return min((story_index.get(s, 999999) for s in stories), default=999999)

    arc_ids        = {n["id"] for n in by_type["arc"]}
    arc_id_to_node = {n["id"]: n for n in by_type["arc"]}

    arc_ordered = sorted(arc_ids, key=_arc_sort_key)
    arc_ordered_nodes = [arc_id_to_node[aid] for aid in arc_ordered if aid in arc_id_to_node]
    _equal_spacing(arc_ordered_nodes, NODE_PLACEMENT_R["arc"])

    # ── Support nodes: sorted by normalized circular mean of connected-scene angles ──
    def _support_sort_angle(node_id: str) -> float:
        connected = []
        for e in edges:
            if e["source"] == node_id and e["target"] in scene_angles:
                connected.append(scene_angles[e["target"]])
            elif e["target"] == node_id and e["source"] in scene_angles:
                connected.append(scene_angles[e["source"]])
        mean = _circular_mean(connected) if connected else START_ANGLE
        return _normalize_angle(mean)

    inner_nodes = [n for n in nodes if n["type"] in INNER_SUPPORT]
    outer_nodes = [n for n in nodes if n["type"] in OUTER_SUPPORT]

    for group, placement_key in [(inner_nodes, "inner"), (outer_nodes, "outer")]:
        if not group:
            continue
        sorted_group = sorted(group, key=lambda n: _support_sort_angle(n["id"]))
        _equal_spacing(sorted_group, NODE_PLACEMENT_R[placement_key])

    return nodes


# ── Main ──────────────────────────────────────────────────────────────────────

def _node_group(node_type: str) -> str:
    if node_type in INNER_SUPPORT:
        return "inner"
    if node_type in OUTER_SUPPORT:
        return "outer"
    return node_type  # arc, story, scene, universe


def main() -> None:
    ap = argparse.ArgumentParser(
        description="Generate a radial universe HTML visualization from a serialize.py JSON output.",
    )
    ap.add_argument("json_path", help="Path to a serialize.py JSON output file")
    ap.add_argument("--output", "-o", default=None, help="Output HTML path")
    ap.add_argument(
        "--min-arc", type=float, default=70.0, metavar="PX",
        help="Minimum arc-length (px) between nodes in each ring (default: 70)",
    )
    args = ap.parse_args()

    json_path = Path(args.json_path)
    if not json_path.exists():
        print(f"Error: file not found: {json_path}", file=sys.stderr)
        sys.exit(1)

    data          = json.loads(json_path.read_text(encoding="utf-8"))
    universe_name = data["universe"]["name"]
    edges         = data.get("edges", [])

    nodes: list[dict] = []
    for n in data.get("nodes", []):
        header = n.get("header", {})
        prose  = n.get("prose", "")
        nodes.append({
            "id":                    n["id"],
            "type":                  n["type"],
            "label":                 extract_label(header, prose),
            "description":           extract_description(prose),
            "attrs":                 build_attrs(header),
            "preconditions":         n.get("resolved_preconditions") or header.get("preconditions") or [],
            "world_change":          header.get("world_change") or [],
            "character_state":       header.get("character_state"),
            "character_state_after": header.get("character_state_after"),
            "emotional_arc":         header.get("emotional_arc") or [],
            "sections":              n.get("sections", {}),
        })

    if not nodes:
        print(f"Error: no nodes found in {json_path}", file=sys.stderr)
        sys.exit(1)

    # Count nodes per ring group, then scale rings to fit.
    node_counts: dict[str, int] = defaultdict(int)
    for n in nodes:
        node_counts[_node_group(n["type"])] += 1
    compute_band_geometry(node_counts, args.min_arc)

    untracked = ROOT / ".untracked"
    untracked.mkdir(exist_ok=True)
    out_path = Path(args.output) if args.output else untracked / f"{universe_name}-radial.html"

    nodes = assign_radial_positions(nodes, edges)

    html = _render_html(nodes, edges, universe_name)
    out_path.write_text(html, encoding="utf-8")
    print(f"Written: {out_path}  ({len(nodes)} nodes, {len(edges)} edges, canvas {CANVAS_SIZE}px)")


# ── HTML template ─────────────────────────────────────────────────────────────

_TEMPLATE_PATH = Path(__file__).resolve().parent / "visualize_radial_template.html"
_HTML_TEMPLATE = _TEMPLATE_PATH.read_text(encoding="utf-8")


def _render_html(nodes: list, edges: list, tag: str) -> str:
    return (
        _HTML_TEMPLATE
        .replace("__TAG__",          tag)
        .replace("__NODES_JSON__",   json.dumps(nodes, indent=2, ensure_ascii=False))
        .replace("__EDGES_JSON__",   json.dumps(edges, indent=2, ensure_ascii=False))
        .replace("__CANVAS_CX__",    str(CANVAS_CX))
        .replace("__CANVAS_CY__",    str(CANVAS_CY))
        .replace("__CANVAS_SIZE__",  str(CANVAS_SIZE))
        .replace("__BAND_META_JSON__", json.dumps(BAND_META))
    )


if __name__ == "__main__":
    main()
