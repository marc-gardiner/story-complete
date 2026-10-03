#!/usr/bin/env python3
"""
tools/visualize.py  —  Story Complete universe visualizer

Reads a serialize.py JSON output and writes a self-contained interactive HTML file.

Usage:
    python tools/serialize.py --universe career-compass --output career-compass.json
    python tools/visualize.py career-compass.json
    python tools/visualize.py career-compass.json --output out.html
"""

from __future__ import annotations

if __package__ in (None, ""):  # executed as a script: python tools/visualize.py
    # Re-enter through the package so relative imports work, then hand over.
    import runpy
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    runpy.run_module("tools.visualize", run_name="__main__")
    raise SystemExit(0)


import argparse
import json
import re
import sys
from collections import defaultdict, deque
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# ── Layout constants ──────────────────────────────────────────────────────────
LEVEL_Y: dict[str, int] = {
    "universe":   80,
    "arc":       210,
    "story":     340,
    "character": 510,
    "scene":     700,
    "condition": 875,
    "object":   1040,
    "location": 1200,
    "rule":     1360,
    "eval_result": 1520,
}

SCENE_FIRST = 500
SCENE_STEP  = 380

MIN_SEP: dict[str, int] = {
    "universe": 260,
    "arc":      260,
    "story":    240,
    "character": 175,
    "scene":    360,
    "condition": 200,
    "location": 215,
    "object":   245,
    "rule":     230,
    "eval_result": 220,
}


# ── Node display helpers ──────────────────────────────────────────────────────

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
    larger of their two min-separations."""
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

    bands: dict[int, list[tuple]] = defaultdict(list)
    for typ in ("universe", "arc", "story", "character", "condition", "object", "location",
                "rule", "eval_result"):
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

def main() -> None:
    ap = argparse.ArgumentParser(
        description="Generate a universe HTML visualization from a serialize.py JSON output.",
    )
    ap.add_argument("json_path", help="Path to a serialize.py JSON output file")
    ap.add_argument("--output", "-o", default=None, help="Output HTML path")
    args = ap.parse_args()

    json_path = Path(args.json_path)
    if not json_path.exists():
        print(f"Error: file not found: {json_path}", file=sys.stderr)
        sys.exit(1)

    data = json.loads(json_path.read_text(encoding="utf-8"))
    universe_name = data["universe"]["name"]
    edges = data.get("edges", [])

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

    untracked = ROOT / ".untracked"
    untracked.mkdir(exist_ok=True)
    out_path = Path(args.output) if args.output else untracked / f"{universe_name}-universe.html"

    nodes = assign_positions(nodes, edges)
    canvas_w = max(n["x"] for n in nodes) + 360
    canvas_h = max(n["y"] for n in nodes) + 260

    html = _render_html(nodes, edges, universe_name, canvas_w, canvas_h)
    out_path.write_text(html, encoding="utf-8")
    print(f"Written: {out_path}  ({len(nodes)} nodes, {len(edges)} edges)")


# ── HTML template ─────────────────────────────────────────────────────────────

_TEMPLATE_PATH = Path(__file__).resolve().parent / "visualize_template.html"
_HTML_TEMPLATE = _TEMPLATE_PATH.read_text(encoding="utf-8")


def _render_html(nodes: list, edges: list, tag: str, canvas_w: int, canvas_h: int) -> str:
    return (
        _HTML_TEMPLATE
        .replace("__TAG__", tag)
        .replace("__NODES_JSON__", json.dumps(nodes, indent=2, ensure_ascii=False))  # author-controlled input — no sanitization required
        .replace("__EDGES_JSON__", json.dumps(edges, indent=2, ensure_ascii=False))
        .replace("__CANVAS_W__", str(canvas_w))
        .replace("__CANVAS_H__", str(canvas_h))
    )


if __name__ == "__main__":
    main()
