#!/usr/bin/env python3
"""
tools/visualize.py

Deterministic constellation graph visualizer for Story Complete.

Reads all constellations/<name>/**/*.md node files, parses their JSON
front-matter, builds a node/edge graph, computes a fixed chronological
layout (scenes ordered left-to-right by narrative chain), and emits a
self-contained HTML file saved inside the constellation folder.

No LLM calls.  No interpretation.  Same inputs → same output, always.

Usage
-----
    python tools/visualize.py
    python tools/visualize.py --constellation three-little-pigs
    python tools/visualize.py --constellation career-compass --output career.html
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import defaultdict, deque
from pathlib import Path

ROOT           = Path(__file__).resolve().parent.parent
CONSTELLATIONS = ROOT / "constellations"

# ── Layout constants ──────────────────────────────────────────────────────────
# Y position (pixels) for each node type row.
LEVEL_Y: dict[str, int] = {
    "story":     100,
    "character": 270,
    "scene":     470,   # the narrative spine
    "location":  670,
    "object":    860,
    "rule":      860,
    "condition": 750,
}
SCENE_FIRST = 460    # x of the leftmost scene
SCENE_STEP  = 400    # horizontal gap between consecutive scenes

# Minimum x-separation enforced between same-type nodes (prevents overlap).
MIN_SEP: dict[str, int] = {
    "story":     240,
    "character": 175,
    "location":  210,
    "object":    230,
    "rule":      230,
    "condition": 210,
}

# Edge types that form the narrative spine (drawn more prominently).
SPINE_TYPES = {"leads_to", "contains"}


# ── Parsing ───────────────────────────────────────────────────────────────────

def parse_file(path: Path) -> tuple[dict | None, str]:
    """Return (json_meta, prose_after_block) for a node markdown file."""
    text = path.read_text(encoding="utf-8")
    m = re.search(r"```json\s*\n([\s\S]*?)\n\s*```", text)
    if not m:
        return None, text
    try:
        meta = json.loads(m.group(1))
    except json.JSONDecodeError:
        return None, text
    return meta, text[m.end():].strip()


def extract_label(meta: dict, prose: str) -> str:
    """Derive a short display label from the first markdown heading or the id."""
    h = re.search(r"^#+\s+(.+)$", prose, re.MULTILINE)
    if h:
        label = h.group(1).strip()
        # Skip labels with unresolved template syntax
        if "{{" in label or "}}" in label:
            return meta["id"].split(".")[-1].replace("-", " ").title()
        # Strip redundant type prefix (e.g. "Scene: The Wolf…" → "The Wolf…")
        label = re.sub(
            r"^(Scene|Character|Location|Object|Story|Rule|Arc):\s*",
            "", label, flags=re.IGNORECASE,
        )
        return label
    return meta["id"].split(".")[-1].replace("-", " ").title()


def extract_description(prose: str) -> str:
    """Return the first plain-text paragraph from prose."""
    for para in prose.split("\n\n"):
        para = para.strip()
        if not para or para.startswith("#") or para.startswith("```"):
            continue
        para = re.sub(r"\*\*(.+?)\*\*", r"\1", para)
        para = re.sub(r"\*(.+?)\*",     r"\1", para)
        para = re.sub(r"`(.+?)`",        r"\1", para)
        return para
    return ""


def build_edges(meta: dict) -> dict[str, list[str]]:
    """
    Collect all outgoing edges declared in a node's JSON block.

    Handles both top-level shorthand fields (primary_character, location,
    object, character, secondary_characters, scenes) and the explicit
    connections block.
    """
    edges: dict[str, list[str]] = defaultdict(list)

    # Top-level shorthand refs
    for field, etype in (
        ("primary_character",   "primary_character"),
        ("location",            "set_in"),
        ("object",              "exercises"),
        ("character",           "involves"),      # story-level protagonist
    ):
        val = meta.get(field)
        if val and isinstance(val, str):
            edges[etype].append(val)

    # secondary_characters → involves
    for sc in meta.get("secondary_characters", []):
        if isinstance(sc, str):
            edges["involves"].append(sc)

    # scenes (story node) → contains
    for s in meta.get("scenes", []):
        if isinstance(s, str):
            edges["contains"].append(s)

    # Explicit connections block
    for k, v in meta.get("connections", {}).items():
        vals = v if isinstance(v, list) else [v]
        for val in vals:
            if isinstance(val, str) and val:
                edges[k].append(val)

    return dict(edges)


def build_attrs(meta: dict) -> dict:
    """Return display attributes — everything except structural graph fields."""
    SKIP = {
        "id", "type", "version", "tags", "connections",
        "primary_character", "secondary_characters",
        "location", "object", "character", "scenes",
    }
    return {k: v for k, v in meta.items() if k not in SKIP}


# ── Layout ────────────────────────────────────────────────────────────────────

def topo_sort_scenes(scene_nodes: list[dict], links: list[dict]) -> list[str]:
    """
    Return scene ids in narrative order (left → right) using leads_to edges.
    Falls back to alphabetical for scenes not connected by leads_to.
    """
    ids = {n["id"] for n in scene_nodes}
    pred: dict[str, set[str]] = defaultdict(set)
    succ: dict[str, list[str]] = defaultdict(list)
    for lnk in links:
        if lnk["type"] == "leads_to" and lnk["source"] in ids and lnk["target"] in ids:
            pred[lnk["target"]].add(lnk["source"])
            succ[lnk["source"]].append(lnk["target"])

    # Kahn's algorithm
    roots = sorted(n["id"] for n in scene_nodes if not pred[n["id"]])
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
    # Append any unreachable scenes
    for n in sorted(scene_nodes, key=lambda n: n["id"]):
        if n["id"] not in visited:
            order.append(n["id"])
    return order


def spread_x(pairs: list[tuple], min_sep: int) -> list[tuple]:
    """
    Given [(node, desired_x), ...], push nodes right until no two are
    closer than min_sep.  Input is sorted by desired_x.
    """
    result: list[tuple] = []
    for obj, x in sorted(pairs, key=lambda t: t[1]):
        if result:
            x = max(x, result[-1][1] + min_sep)
        result.append((obj, x))
    return result


def assign_positions(nodes: list[dict], links: list[dict]) -> list[dict]:
    """Compute and attach x, y to every node dict (modifies in place)."""
    by_type: dict[str, list[dict]] = defaultdict(list)
    for n in nodes:
        by_type[n["type"]].append(n)

    # 1. Scene spine — chronological left to right
    scene_order = topo_sort_scenes(by_type["scene"], links)
    scene_x: dict[str, float] = {
        sid: SCENE_FIRST + i * SCENE_STEP
        for i, sid in enumerate(scene_order)
    }
    for n in by_type["scene"]:
        n["x"] = scene_x[n["id"]]
        n["y"] = LEVEL_Y["scene"]

    # 2. All other types: preferred x = average x of connected scenes
    scene_xs = list(scene_x.values())
    center = (min(scene_xs) + max(scene_xs)) / 2 if scene_xs else SCENE_FIRST

    def avg_scene_x(node_id: str) -> float:
        xs = [
            scene_x[lnk["target"]]
            for lnk in links
            if lnk["source"] == node_id and lnk["target"] in scene_x
        ] + [
            scene_x[lnk["source"]]
            for lnk in links
            if lnk["target"] == node_id and lnk["source"] in scene_x
        ]
        return sum(xs) / len(xs) if xs else center

    for typ in ("story", "character", "location", "object", "rule", "condition"):
        group = by_type[typ]
        if not group:
            continue
        pairs = [(n, avg_scene_x(n["id"])) for n in group]
        for n, x in spread_x(pairs, MIN_SEP.get(typ, 190)):
            n["x"] = round(x)
            n["y"] = LEVEL_Y.get(typ, 900)  # Default to bottom for unknown types

    return nodes


# ── Entry point ───────────────────────────────────────────────────────────────

def main() -> None:
    ap = argparse.ArgumentParser(description="Generate a constellation HTML visualization.")
    ap.add_argument("--constellation", default="three-little-pigs",
                    help="Constellation folder name (default: three-little-pigs)")
    ap.add_argument("--output", default=None,
                    help="Output HTML path (default: constellations/<name>/<name>-constellation.html)")
    args = ap.parse_args()

    constellation_dir = CONSTELLATIONS / args.constellation
    if not constellation_dir.is_dir():
        print(f"Constellation directory not found: {constellation_dir}", file=sys.stderr)
        sys.exit(1)

    out_path = Path(args.output) if args.output else constellation_dir / f"{args.constellation}-constellation.html"

    # Collect all nodes from all subdirectories of the constellation
    nodes: list[dict] = []
    node_ids: set[str] = set()
    for md in sorted(constellation_dir.rglob("*.md")):
        meta, prose = parse_file(md)
        if not meta:
            continue
        edges = build_edges(meta)
        nodes.append({
            "id":          meta["id"],
            "type":        meta["type"],
            "label":       extract_label(meta, prose),
            "description": extract_description(prose),
            "attrs":       build_attrs(meta),
            "connections": edges,   # kept for sidebar rendering
        })
        node_ids.add(meta["id"])

    if not nodes:
        print(f"No nodes found in constellation '{args.constellation}'.", file=sys.stderr)
        sys.exit(1)

    # Build directed edge list (deduplicated)
    links: list[dict] = []
    seen: set[tuple] = set()
    for node in nodes:
        for etype, targets in node["connections"].items():
            for tid in targets:
                if tid not in node_ids:
                    continue
                # Normalise follows_from to leads_to (reverse direction)
                if etype == "follows_from":
                    key = (tid, node["id"], "leads_to")
                    if key not in seen:
                        seen.add(key)
                        links.append({"source": tid, "target": node["id"], "type": "leads_to"})
                else:
                    key = (node["id"], tid, etype)
                    if key not in seen:
                        seen.add(key)
                        links.append({"source": node["id"], "target": tid, "type": etype})

    nodes = assign_positions(nodes, links)

    canvas_w = max(n["x"] for n in nodes) + 320
    canvas_h = max(n["y"] for n in nodes) + 220

    html = _render_html(nodes, links, args.constellation, canvas_w, canvas_h)
    out_path.write_text(html, encoding="utf-8")
    print(f"Written: {out_path}  ({len(nodes)} nodes, {len(links)} edges)")


# ── HTML template ─────────────────────────────────────────────────────────────

def _render_html(nodes: list, links: list, tag: str,
                 canvas_w: int, canvas_h: int) -> str:
    nodes_json  = json.dumps(nodes,  indent=2, ensure_ascii=False)
    links_json  = json.dumps(links,  indent=2, ensure_ascii=False)

    return """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>""" + tag + """ — Constellation Map</title>
<script src="https://d3js.org/d3.v7.min.js"></script>
<style>
  *{box-sizing:border-box;margin:0;padding:0}
  body{font-family:'Georgia',serif;background:#0d1117;color:#e6edf3;
       height:100vh;display:flex;flex-direction:column;overflow:hidden}

  header{padding:12px 24px;background:#161b22;border-bottom:1px solid #30363d;
         display:flex;align-items:center;gap:14px;flex-shrink:0}
  header h1{font-size:1.05rem;font-weight:600;letter-spacing:.04em;color:#f0f6fc}
  .subtitle{font-size:.72rem;color:#8b949e;font-family:'Courier New',monospace}
  .tag-chip{font-size:.62rem;padding:2px 9px;border-radius:10px;
            font-family:'Courier New',monospace;font-weight:700;
            background:#1f3a5c;color:#58a6ff;border:1px solid #1f6feb;margin-left:auto}

  .main{display:flex;flex:1;overflow:hidden}

  #graph{flex:1;position:relative;overflow:hidden}
  svg{width:100%;height:100%}

  /* ── Sidebar ── */
  #sidebar{width:310px;background:#161b22;border-left:1px solid #30363d;
           overflow-y:auto;flex-shrink:0}
  #sb-header{padding:14px 16px;border-bottom:1px solid #30363d;
             background:#0d1117;position:sticky;top:0;z-index:1}
  .type-badge{display:inline-block;font-size:.58rem;padding:2px 8px;
              border-radius:10px;font-family:'Courier New',monospace;
              font-weight:700;text-transform:uppercase;letter-spacing:.08em;margin-bottom:5px}
  #sb-name{font-size:.98rem;font-weight:600;color:#f0f6fc}
  #sb-id{font-size:.68rem;color:#8b949e;font-family:'Courier New',monospace;margin-top:3px}
  #sb-body{padding:14px}
  .ds{margin-bottom:14px}
  .ds h3{font-size:.65rem;text-transform:uppercase;letter-spacing:.1em;
         color:#8b949e;margin-bottom:6px;font-family:'Courier New',monospace}
  .ds p{font-size:.8rem;line-height:1.6;color:#c9d1d9}
  .attr-row{display:flex;justify-content:space-between;align-items:flex-start;
            padding:4px 0;border-bottom:1px solid #21262d;font-size:.76rem;
            gap:8px}
  .attr-row .key{color:#8b949e;font-family:'Courier New',monospace;flex-shrink:0}
  .attr-row .val{color:#79c0ff;font-weight:600;text-align:right;
                 word-break:break-word;max-width:170px}
  .pill{display:inline-block;margin:2px 3px;padding:2px 8px;border-radius:10px;
        font-size:.66rem;font-family:'Courier New',monospace;cursor:pointer;
        border:1px solid transparent;transition:opacity .15s,transform .15s}
  .pill:hover{opacity:.8;transform:scale(1.05)}
  .empty{padding:48px 24px;text-align:center;color:#484f58}
  .empty .icon{font-size:2.2rem;margin-bottom:10px}
  .empty p{font-size:.8rem;line-height:1.6}

  /* ── Legend ── */
  #legend{position:absolute;bottom:18px;left:18px;
          background:rgba(22,27,34,.93);border:1px solid #30363d;
          border-radius:8px;padding:11px 15px;backdrop-filter:blur(4px)}
  #legend h4{font-size:.62rem;text-transform:uppercase;letter-spacing:.1em;
             color:#8b949e;margin-bottom:7px;font-family:'Courier New',monospace}
  .li{display:flex;align-items:center;gap:8px;margin-bottom:4px;
      font-size:.73rem;color:#c9d1d9}
  .ld{width:11px;height:11px;border-radius:50%;flex-shrink:0}

  /* ── Controls ── */
  #ctrl{position:absolute;top:14px;right:14px;display:flex;flex-direction:column;gap:4px}
  .cb{width:30px;height:30px;background:#161b22;border:1px solid #30363d;
      border-radius:6px;color:#c9d1d9;font-size:.95rem;cursor:pointer;
      display:flex;align-items:center;justify-content:center;transition:background .15s}
  .cb:hover{background:#21262d}

  /* ── SVG node/edge styles ── */
  .edge{fill:none;transition:stroke-opacity .2s,stroke-width .2s}
  .node-g{cursor:pointer}
  .node-g .shape{transition:filter .2s,stroke-width .2s}
  .node-g:hover .shape{filter:brightness(1.25)}
  .node-g.sel .shape{stroke-width:3.5px!important}
  .node-g.dim .shape{opacity:.18}
  .node-g.dim text{opacity:.18}
  .n-label{font-size:11px;fill:#e6edf3;font-family:'Georgia',serif;
           pointer-events:none;text-anchor:middle}
  .n-sub{font-size:9px;fill:#8b949e;font-family:'Courier New',monospace;
         pointer-events:none;text-anchor:middle}
</style>
</head>
<body>

<header>
  <div>
    <h1>""" + tag + """ — Constellation Map</h1>
    <div class="subtitle" id="stat-line">loading…</div>
  </div>
  <div class="tag-chip">""" + tag + """</div>
</header>

<div class="main">
  <div id="graph">
    <svg id="svg"></svg>
    <div id="legend">
      <h4>Node Types</h4>
      <div class="li"><div class="ld" style="background:#f78166"></div>Story</div>
      <div class="li"><div class="ld" style="background:#56d364"></div>Character</div>
      <div class="li"><div class="ld" style="background:#e3b341"></div>Location</div>
      <div class="li"><div class="ld" style="background:#bc8cff"></div>Object</div>
      <div class="li"><div class="ld" style="background:#ff7b72"></div>Rule</div>
      <div class="li"><div class="ld" style="background:#a371f7"></div>Condition</div>
      <h4 style="margin-top:10px">Scene Types</h4>
      <div class="li"><div class="ld" style="background:#79c0ff"></div>Threshold</div>
      <div class="li"><div class="ld" style="background:#7ee787"></div>Standard</div>
      <div class="li"><div class="ld" style="background:#f0b149"></div>Interlude</div>
      <div class="li"><div class="ld" style="background:#a371f7"></div>Resolution</div>
    </div>
    <div id="ctrl">
      <button class="cb" id="z-in"  title="Zoom in">+</button>
      <button class="cb" id="z-out" title="Zoom out">−</button>
      <button class="cb" id="z-fit" title="Fit to view">⌂</button>
    </div>
  </div>

  <div id="sidebar">
    <div class="empty" id="empty-state">
      <div class="icon">✦</div>
      <p>Click any node to inspect its details and connections.</p>
    </div>
    <div id="node-detail" style="display:none">
      <div id="sb-header">
        <div id="sb-badge" class="type-badge"></div>
        <div id="sb-name"></div>
        <div id="sb-id"></div>
      </div>
      <div id="sb-body"></div>
    </div>
  </div>
</div>

<script>
// ── Data injected by visualize.py ─────────────────────────────────────────
const NODES = """ + nodes_json + """;
const LINKS = """ + links_json + """;
const CANVAS_W = """ + str(canvas_w) + """;
const CANVAS_H = """ + str(canvas_h) + """;

// ── Type metadata ─────────────────────────────────────────────────────────
const TYPE = {
  story:     { color:'#f78166', stroke:'#ff9580', shape:'star'    },
  character: { color:'#56d364', stroke:'#7ee787', shape:'circle'  },
  location:  { color:'#e3b341', stroke:'#f0c96d', shape:'diamond' },
  object:    { color:'#bc8cff', stroke:'#d2a8ff', shape:'circle'  },
  rule:      { color:'#ff7b72', stroke:'#ffa198', shape:'hex'     },
  condition: { color:'#a371f7', stroke:'#d2a8ff', shape:'circle'  },
};

// ── Scene type colors (structural role) ─────────────────────────────────────
const SCENE_TYPE_COLOR = {
  threshold:  { color:'#79c0ff', stroke:'#58a6ff' },  // Blue: entry
  standard:   { color:'#7ee787', stroke:'#56d364' },  // Green: narrative beat
  interlude:  { color:'#f0b149', stroke:'#d29922' },  // Gold: bridge
  resolution: { color:'#a371f7', stroke:'#8957e5' },  // Purple: ending
};

const EDGE_COLOR = {
  leads_to:         '#ffa657',
  contains:         '#f78166',
  primary_character:'#7ee787',
  involves:         '#56d364',
  set_in:           '#e3b341',
  exercises:        '#bc8cff',
  rules_in_effect:  '#ff7b72',
  applies_to:       '#ff7b72',
  contrasts_with:   '#6e7681',
  threatens:        '#f85149',
  requires:         '#8b949e',
};
const EDGE_WIDTH = { leads_to:2.5, contains:2, primary_character:1.8 };
const EDGE_DASH  = { contrasts_with:'6 4', threatens:'4 3' };
const SPINE      = new Set(['leads_to','contains']);

// ── Node radii (approximate, used for port calculation) ──────────────────
const NODE_R = { story:30, scene:23, character:20, location:20, object:20, rule:20, condition:20 };

// ── Index ─────────────────────────────────────────────────────────────────
const byId = Object.fromEntries(NODES.map(n => [n.id, n]));

document.getElementById('stat-line').textContent =
  `${NODES.length} nodes · ${LINKS.length} edges`;

// ── SVG + zoom ───────────────────────────────────────────────────────────
const svg  = d3.select('#svg');
const root = svg.append('g');

const zoom = d3.zoom().scaleExtent([0.15, 4])
  .on('zoom', e => root.attr('transform', e.transform));
svg.call(zoom).on('dblclick.zoom', null);

function fitView() {
  const el = svg.node();
  const vw = el.clientWidth, vh = el.clientHeight;
  const scale = Math.min(vw / CANVAS_W, vh / CANVAS_H) * 0.88;
  const tx = (vw - CANVAS_W * scale) / 2;
  const ty = (vh - CANVAS_H * scale) / 2;
  svg.transition().duration(400)
    .call(zoom.transform, d3.zoomIdentity.translate(tx, ty).scale(scale));
}

// ── Arrow markers ─────────────────────────────────────────────────────────
const defs = svg.append('defs');
Object.entries(EDGE_COLOR).forEach(([type, color]) => {
  defs.append('marker')
    .attr('id', 'arr-' + type)
    .attr('viewBox', '0 -5 10 10')
    .attr('refX', 1).attr('refY', 0)
    .attr('markerWidth', 6).attr('markerHeight', 6)
    .attr('orient', 'auto')
    .append('path').attr('d', 'M0,-5L10,0L0,5')
    .attr('fill', color);
});

// ── Edge path calculation ─────────────────────────────────────────────────
function port(node, other) {
  const r = NODE_R[node.type] || 20;
  const dx = other.x - node.x, dy = other.y - node.y;
  const dist = Math.sqrt(dx*dx + dy*dy) || 1;
  return { x: node.x + dx/dist * r, y: node.y + dy/dist * r };
}

function edgePath(lnk) {
  const s = byId[lnk.source], t = byId[lnk.target];
  if (!s || !t) return '';
  const ARROW_GAP = 8;
  const sr = NODE_R[s.type] || 20, tr = (NODE_R[t.type] || 20) + ARROW_GAP;
  const dx = t.x - s.x, dy = t.y - s.y;
  const dist = Math.sqrt(dx*dx + dy*dy) || 1;
  // Source port — exit from node boundary toward target
  const spx = s.x + dx/dist * sr, spy = s.y + dy/dist * sr;
  // Target port — stop just before node boundary (arrowhead gap)
  const tpx = t.x - dx/dist * tr, tpy = t.y - dy/dist * tr;

  if (Math.abs(dy) < 35 && Math.abs(dx) > 60) {
    // Same-row connection: arc above both nodes
    const h = 65 + Math.abs(dx) * 0.08;
    return `M${spx},${spy} C${spx},${spy-h} ${tpx},${tpy-h} ${tpx},${tpy}`;
  }
  // Cross-row: smooth S-curve
  const cy = Math.abs(dy) * 0.45;
  const sign = dy > 0 ? 1 : -1;
  return `M${spx},${spy} C${spx},${spy+sign*cy} ${tpx},${tpy-sign*cy} ${tpx},${tpy}`;
}

// ── Draw edges ────────────────────────────────────────────────────────────
const edgeSel = root.append('g').selectAll('path')
  .data(LINKS).join('path')
  .attr('class', 'edge')
  .attr('d', edgePath)
  .attr('stroke',       l => EDGE_COLOR[l.type] || '#8b949e')
  .attr('stroke-width', l => EDGE_WIDTH[l.type] || 1.2)
  .attr('stroke-dasharray', l => EDGE_DASH[l.type] || null)
  .attr('stroke-opacity', l => SPINE.has(l.type) ? 0.7 : 0.38)
  .attr('marker-end',   l => `url(#arr-${l.type})`);

// ── Draw nodes ────────────────────────────────────────────────────────────
function appendShape(sel, node) {
  let meta = TYPE[node.type] || TYPE.scene;
  // Override scene colors with scene_type if available
  if (node.type === 'scene' && node.attrs && node.attrs.scene_type && SCENE_TYPE_COLOR[node.attrs.scene_type]) {
    const sceneTypeMeta = SCENE_TYPE_COLOR[node.attrs.scene_type];
    meta = { ...meta, color: sceneTypeMeta.color, stroke: sceneTypeMeta.stroke };
  }
  const r = NODE_R[node.type] || 20;
  const common = { fill: meta.color, stroke: meta.stroke, 'stroke-width': 2 };

  switch (meta.shape) {
    case 'circle':
      sel.append('circle').attrs({ r, ...common }).attr('class','shape');
      break;
    case 'rect':
      sel.append('rect').attrs({
        x: -r, y: -(r*0.65), width: r*2, height: r*1.3, rx: 6, ...common
      }).attr('class','shape');
      break;
    case 'diamond': {
      const s = r * 1.3;
      sel.append('polygon')
        .attr('points', `0,${-s} ${s},0 0,${s} ${-s},0`)
        .attrs(common).attr('class','shape');
      break;
    }
    case 'hex': {
      const pts = d3.range(6).map(i => {
        const a = Math.PI/180 * (60*i - 30);
        return `${r*Math.cos(a)},${r*Math.sin(a)}`;
      }).join(' ');
      sel.append('polygon').attr('points', pts).attrs(common).attr('class','shape');
      break;
    }
    case 'star': {
      const outer = r, inner = r * 0.45, n = 5;
      const pts = d3.range(n*2).map(i => {
        const a = Math.PI/n * i - Math.PI/2;
        const rad = i%2===0 ? outer : inner;
        return `${rad*Math.cos(a)},${rad*Math.sin(a)}`;
      }).join(' ');
      sel.append('polygon').attr('points', pts).attrs(common).attr('class','shape');
      break;
    }
  }
}

// D3 v7 needs .attrs via a small polyfill
d3.selection.prototype.attrs = function(map) {
  return Object.entries(map).reduce((sel,[k,v]) => sel.attr(k,v), this);
};

const nodeContainer = root.append('g');
const allNodeGroups = nodeContainer.selectAll('g').data(NODES, d => d.id);
const nodeSel = allNodeGroups.enter().append('g').merge(allNodeGroups);

nodeSel
  .attr('class', 'node-g')
  .attr('transform', d => `translate(${d.x},${d.y})`);

nodeSel.each(function(d) {
  const sel = d3.select(this);
  // Only append shapes/text if not already present (for enter selection)
  if (sel.select('circle, rect, polygon').empty() && sel.select('text').empty()) {
    appendShape(sel, d);
    sel.append('text').attr('class','n-label').attr('x', 0).attr('y', (NODE_R[d.type]||20) + 16).text(d.label);
    sel.append('text').attr('class','n-sub').attr('x', 0).attr('y', (NODE_R[d.type]||20) + 27).text(d.type);
  }
});

// ── Interaction ───────────────────────────────────────────────────────────
let selected = null;

nodeSel.on('click', (e, d) => { e.stopPropagation(); select(d); });
svg.on('click', () => { selected = null; clearSel(); hideDetail(); });

function select(d) {
  selected = d;
  // Highlight neighbours
  const neighbours = new Set([d.id]);
  LINKS.forEach(l => {
    if (l.source === d.id) neighbours.add(l.target);
    if (l.target === d.id) neighbours.add(l.source);
  });
  nodeSel
    .classed('sel', n => n.id === d.id)
    .classed('dim', n => !neighbours.has(n.id));
  edgeSel
    .attr('stroke-opacity', l =>
      l.source === d.id || l.target === d.id
        ? (SPINE.has(l.type) ? 0.95 : 0.75)
        : 0.06)
    .attr('stroke-width', l =>
      l.source === d.id || l.target === d.id
        ? (EDGE_WIDTH[l.type] || 1.2) * 1.6
        : EDGE_WIDTH[l.type] || 1.2);
  showDetail(d);
}

function clearSel() {
  nodeSel.classed('sel', false).classed('dim', false);
  edgeSel
    .attr('stroke-opacity', l => SPINE.has(l.type) ? 0.7 : 0.38)
    .attr('stroke-width',   l => EDGE_WIDTH[l.type] || 1.2);
}

// ── Sidebar ───────────────────────────────────────────────────────────────
function hideDetail() {
  document.getElementById('empty-state').style.display  = '';
  document.getElementById('node-detail').style.display  = 'none';
}

function showDetail(node) {
  document.getElementById('empty-state').style.display = 'none';
  document.getElementById('node-detail').style.display = '';

  const meta = TYPE[node.type] || TYPE.scene;
  const badge = document.getElementById('sb-badge');
  badge.textContent = node.type;
  Object.assign(badge.style, {
    background:   meta.color + '22',
    color:        meta.color,
    borderColor:  meta.color + '66',
    border:       '1px solid ' + meta.color + '66',
  });
  document.getElementById('sb-name').textContent = node.label;
  document.getElementById('sb-id').textContent   = node.id;

  const body = document.getElementById('sb-body');
  body.innerHTML = '';

  // Description
  if (node.description) {
    body.appendChild(section('Description',
      `<p>${node.description}</p>`));
  }

  // Attributes
  const SKIP_ATTRS = new Set(['description']);
  const attrs = Object.entries(node.attrs || {}).filter(([k]) => !SKIP_ATTRS.has(k));
  if (attrs.length) {
    const rows = attrs.map(([k, v]) => {
      const valStr = Array.isArray(v)
        ? v.map(x => typeof x === 'object' ? (x.description || JSON.stringify(x)) : x).join('; ')
        : typeof v === 'object' ? JSON.stringify(v) : String(v);
      return `<div class="attr-row"><span class="key">${k}</span><span class="val">${valStr}</span></div>`;
    }).join('');
    body.appendChild(section('Attributes', rows));
  }

  // Connections
  const outgoing = LINKS.filter(l => l.source === node.id);
  const incoming = LINKS.filter(l => l.target === node.id);
  if (outgoing.length || incoming.length) {
    const grouped = {};
    outgoing.forEach(l => (grouped[l.type] ??= []).push({ id: l.target }));
    incoming.forEach(l => (grouped['← ' + l.type] ??= []).push({ id: l.source }));
    const inner = Object.entries(grouped).map(([type, items]) => {
      const pills = items.map(item => {
        const n = byId[item.id];
        const c = n ? (TYPE[n.type] || TYPE.scene).color : '#8b949e';
        return `<span class="pill" style="background:${c}22;color:${c};border-color:${c}55"
          data-id="${item.id}" title="${item.id}">${n ? n.label : item.id}</span>`;
      }).join('');
      return `<div style="margin-bottom:8px">
        <div style="font-size:.65rem;color:#8b949e;font-family:'Courier New',monospace;
             margin-bottom:3px">${type}</div>
        <div>${pills}</div></div>`;
    }).join('');
    body.appendChild(section('Connections', inner));
  }

  // Wire pill clicks
  body.querySelectorAll('[data-id]').forEach(el => {
    el.addEventListener('click', () => {
      const n = byId[el.dataset.id];
      if (n) select(n);
    });
  });
}

function section(title, inner) {
  const div = document.createElement('div');
  div.className = 'ds';
  div.innerHTML = `<h3>${title}</h3>${inner}`;
  return div;
}

// ── Controls ──────────────────────────────────────────────────────────────
document.getElementById('z-in').onclick  = () => svg.transition().call(zoom.scaleBy, 1.4);
document.getElementById('z-out').onclick = () => svg.transition().call(zoom.scaleBy, 0.72);
document.getElementById('z-fit').onclick = fitView;

// Initial fit
fitView();
</script>
</body>
</html>"""


if __name__ == "__main__":
    main()
