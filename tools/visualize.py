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

def parse_file(path: Path) -> tuple[dict | None, str]:
    """Return (json_meta, prose) for a node markdown file, or (None, text) on failure."""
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

def main() -> None:
    ap = argparse.ArgumentParser(description="Generate a universe HTML visualization.")
    ap.add_argument("--universe", "-c", default="three-pigs",
                    help="Universe folder name (default: three-pigs)")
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

    cdir = UNIVERSES / args.universe
    if not cdir.is_dir():
        print(f"Universe not found: {cdir}", file=sys.stderr)
        sys.exit(1)

    untracked = ROOT / ".untracked"
    untracked.mkdir(exist_ok=True)
    out_path = Path(args.output) if args.output else untracked / f"{args.universe}-universe.html"

    # Pass 1 — collect metadata and prose; build node_ids set
    raw: list[tuple[dict, str]] = []
    for md in sorted(cdir.rglob("*.md")):
        meta, prose = parse_file(md)
        if meta and "id" in meta and "type" in meta:
            raw.append((meta, prose))

    if not raw:
        print(f"No valid nodes in '{args.universe}'.", file=sys.stderr)
        sys.exit(1)

    node_ids = {meta["id"] for meta, _ in raw}

    # Pass 2 — build node dicts and edge list
    nodes: list[dict] = []
    all_edges: list[dict] = []
    for meta, prose in raw:
        edges = build_edges(meta, node_ids)
        all_edges.extend(edges)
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
        })

    # Global edge deduplication
    seen: set[tuple] = set()
    edges: list[dict] = []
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

_HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>__TAG__ — Universe Map</title>
<script src="https://d3js.org/d3.v7.min.js"></script>
<style>
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:'Georgia',serif;background:#0d1117;color:#e6edf3;
     height:100vh;display:flex;flex-direction:column;overflow:hidden}

header{padding:10px 20px;background:#161b22;border-bottom:1px solid #30363d;
       display:flex;align-items:center;gap:12px;flex-shrink:0}
header h1{font-size:1rem;font-weight:600;letter-spacing:.04em;color:#f0f6fc}
.subtitle{font-size:.7rem;color:#8b949e;font-family:'Courier New',monospace}
.tag-chip{font-size:.6rem;padding:2px 9px;border-radius:10px;
          font-family:'Courier New',monospace;font-weight:700;
          background:#1f3a5c;color:#58a6ff;border:1px solid #1f6feb;margin-left:auto}

.main{display:flex;flex:1;overflow:hidden}

#graph{flex:1;position:relative;overflow:hidden}
svg{width:100%;height:100%}

/* Sidebar */
#sidebar{width:320px;background:#161b22;border-left:1px solid #30363d;
         overflow-y:auto;flex-shrink:0;font-size:.8rem}
#sb-header{padding:12px 14px;border-bottom:1px solid #30363d;
           background:#0d1117;position:sticky;top:0;z-index:1}
.type-badge{display:inline-block;font-size:.56rem;padding:2px 8px;
            border-radius:10px;font-family:'Courier New',monospace;
            font-weight:700;text-transform:uppercase;letter-spacing:.08em;margin-bottom:4px}
#sb-name{font-size:.95rem;font-weight:600;color:#f0f6fc}
#sb-id{font-size:.65rem;color:#8b949e;font-family:'Courier New',monospace;margin-top:2px}
#sb-body{padding:12px}

.sec{margin-bottom:14px}
.sec-title{font-size:.62rem;text-transform:uppercase;letter-spacing:.1em;
           color:#8b949e;margin-bottom:6px;font-family:'Courier New',monospace;
           padding-bottom:3px;border-bottom:1px solid #21262d}
.sec p{font-size:.78rem;line-height:1.6;color:#c9d1d9}
.attr-row{display:flex;justify-content:space-between;align-items:flex-start;
          padding:3px 0;border-bottom:1px solid #21262d;gap:8px}
.attr-row .key{color:#8b949e;font-family:'Courier New',monospace;font-size:.72rem;flex-shrink:0}
.attr-row .val{color:#79c0ff;font-weight:600;text-align:right;
               word-break:break-word;max-width:175px;font-size:.72rem}
.pill{display:inline-block;margin:2px 3px;padding:2px 8px;border-radius:10px;
      font-size:.63rem;font-family:'Courier New',monospace;cursor:pointer;
      border:1px solid transparent;transition:opacity .15s,transform .15s}
.pill:hover{opacity:.8;transform:scale(1.05)}
.cond-row{background:#1c2128;border-radius:5px;padding:6px 8px;margin-bottom:5px}
.cond-row .cond-id{font-size:.63rem;color:#79c0ff;font-family:'Courier New',monospace;margin-bottom:2px}
.cond-row .cond-desc{font-size:.73rem;color:#c9d1d9;line-height:1.5}
.pc-row{background:#1c2128;border-radius:5px;padding:5px 8px;margin-bottom:5px;font-size:.73rem;color:#c9d1d9}
.pc-row .pc-src{font-size:.63rem;color:#e3b341;font-family:'Courier New',monospace;margin-bottom:1px}

.empty{padding:44px 20px;text-align:center;color:#484f58}
.empty .icon{font-size:2rem;margin-bottom:8px}
.empty p{font-size:.78rem;line-height:1.6}

/* Legend */
#legend{position:absolute;bottom:16px;left:16px;
        background:rgba(22,27,34,.95);border:1px solid #30363d;
        border-radius:8px;padding:10px 14px;backdrop-filter:blur(4px)}
#legend h4{font-size:.58rem;text-transform:uppercase;letter-spacing:.1em;
           color:#8b949e;margin-bottom:6px;font-family:'Courier New',monospace}
#legend h4+h4{margin-top:8px}
.li{display:flex;align-items:center;gap:7px;margin-bottom:3px;font-size:.7rem;color:#c9d1d9}
.ld{width:10px;height:10px;border-radius:50%;flex-shrink:0}
.ld.hex{border-radius:2px}

/* Controls */
#ctrl{position:absolute;top:12px;right:12px;display:flex;flex-direction:column;gap:4px}
.cb{width:28px;height:28px;background:#161b22;border:1px solid #30363d;
    border-radius:6px;color:#c9d1d9;font-size:.9rem;cursor:pointer;
    display:flex;align-items:center;justify-content:center;transition:background .15s}
.cb:hover{background:#21262d}

/* SVG */
.edge{fill:none;transition:stroke-opacity .2s,stroke-width .2s}
.node-g{cursor:pointer}
.node-g .shape{transition:filter .2s,stroke-width .2s}
.node-g:hover .shape{filter:brightness(1.3)}
.node-g.sel .shape{stroke-width:3.5px!important}
.node-g.dim .shape{opacity:.15}
.node-g.dim text{opacity:.15}
.n-label{font-size:11px;fill:#e6edf3;font-family:'Georgia',serif;
         pointer-events:none;text-anchor:middle}
.n-sub{font-size:9px;fill:#8b949e;font-family:'Courier New',monospace;
       pointer-events:none;text-anchor:middle}
</style>
</head>
<body>

<header>
  <div>
    <h1>__TAG__ — Universe Map</h1>
    <div class="subtitle" id="stat-line">loading…</div>
  </div>
  <div class="tag-chip">__TAG__</div>
</header>

<div class="main">
  <div id="graph">
    <svg id="svg"></svg>
    <div id="legend">
      <h4>Node Types</h4>
      <div class="li"><div class="ld" style="background:#f78166"></div>Story / Arc</div>
      <div class="li"><div class="ld" style="background:#56d364"></div>Character</div>
      <div class="li"><div class="ld" style="background:#a371f7"></div>Condition</div>
      <div class="li"><div class="ld" style="background:#e3b341"></div>Location</div>
      <div class="li"><div class="ld" style="background:#bc8cff"></div>Object</div>
      <div class="li"><div class="ld hex"></div>Rule</div>
      <h4>Scene Types</h4>
      <div class="li"><div class="ld" style="background:#79c0ff"></div>Threshold</div>
      <div class="li"><div class="ld" style="background:#7ee787"></div>Standard</div>
      <div class="li"><div class="ld" style="background:#f0b149"></div>Interlude</div>
      <div class="li"><div class="ld" style="background:#d2a8ff"></div>Resolution</div>
      <h4>Emotion Ring (left→right)</h4>
      <div class="li"><div class="ld" style="background:#ff6b6b"></div>Fear</div>
      <div class="li"><div class="ld" style="background:#ff8c42"></div>Anger</div>
      <div class="li"><div class="ld" style="background:#6bcb77"></div>Disgust</div>
      <div class="li"><div class="ld" style="background:#4d9de0"></div>Sadness</div>
      <div class="li"><div class="ld" style="background:#e1bc29"></div>Surprise</div>
      <div class="li"><div class="ld" style="background:#f9c74f"></div>Joy</div>
      <div class="li"><div class="ld" style="background:#f4a0d6"></div>Love</div>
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
// ── Injected data ─────────────────────────────────────────────────────────
const NODES = __NODES_JSON__;
const EDGES = __EDGES_JSON__;
const CANVAS_W = __CANVAS_W__;
const CANVAS_H = __CANVAS_H__;

// ── Type metadata ─────────────────────────────────────────────────────────
const TYPE = {
  universe: { color:'#f78166', stroke:'#ff9580', shape:'star'    },
  story:         { color:'#f78166', stroke:'#ff9580', shape:'star'    },
  arc:           { color:'#f78166', stroke:'#ff9580', shape:'star'    },
  character:     { color:'#56d364', stroke:'#7ee787', shape:'circle'  },
  condition:     { color:'#a371f7', stroke:'#c9b1ff', shape:'diamond' },
  location:      { color:'#e3b341', stroke:'#f0c96d', shape:'diamond' },
  object:        { color:'#bc8cff', stroke:'#d2a8ff', shape:'circle'  },
  rule:          { color:'#8b949e', stroke:'#adbac7', shape:'hex'     },
};

const SCENE_COLOR = {
  threshold:  { color:'#79c0ff', stroke:'#58a6ff' },
  standard:   { color:'#7ee787', stroke:'#56d364' },
  interlude:  { color:'#f0b149', stroke:'#d29922' },
  resolution: { color:'#d2a8ff', stroke:'#a371f7' },
  _default:   { color:'#58a6ff', stroke:'#1f6feb' },
};

// ── Emotion vocabulary ────────────────────────────────────────────────────
const EMOTION_COLOR = {
  fear:     '#ff6b6b',
  anger:    '#ff8c42',
  disgust:  '#6bcb77',
  sadness:  '#4d9de0',
  surprise: '#e1bc29',
  joy:      '#f9c74f',
  love:     '#f4a0d6',
};

const EMOTION_PRIMARY = {
  // fear
  fear:true, scared:'fear', anxious:'fear', insecure:'fear', weak:'fear', rejected:'fear', threatened:'fear',
  helpless:'fear', frightened:'fear', overwhelmed:'fear', worried:'fear', inadequate:'fear', inferior:'fear',
  worthless:'fear', insignificant:'fear', excluded:'fear', persecuted:'fear', nervous:'fear', exposed:'fear',
  // anger
  anger:true, let_down:'anger', humiliated:'anger', bitter:'anger', mad:'anger', aggressive:'anger',
  frustrated:'anger', distant:'anger', critical:'anger', betrayed:'anger', resentful:'anger',
  disrespected:'anger', ridiculed:'anger', indignant:'anger', violated:'anger', furious:'anger',
  jealous:'anger', provoked:'anger', hostile:'anger', infuriated:'anger', annoyed:'anger',
  withdrawn:'anger', numb:'anger', skeptical:'anger', dismissive:'anger',
  // disgust
  disgust:true, disapproving:'disgust', disappointed:'disgust', awful:'disgust', repelled:'disgust',
  judgmental:'disgust', embarrassed:'disgust', appalled:'disgust', revolted:'disgust',
  nauseated:'disgust', detestable:'disgust', horrified:'disgust', hesitant:'disgust',
  // sadness
  sadness:true, hurt:'sadness', depressed:'sadness', sorrow:'sadness', guilty:'sadness',
  lonely:'sadness', bored:'sadness', anguished:'sadness', agony:'sadness', unhappy:'sadness',
  grief:'sadness', powerless:'sadness', despair:'sadness', remorseful:'sadness', ashamed:'sadness',
  isolated:'sadness', abandoned:'sadness', apathetic:'sadness', indifferent:'sadness',
  // surprise
  surprise:true, stunned:'surprise', confused:'surprise', amazed:'surprise', overcome:'surprise',
  moved:'surprise', shocked:'surprise', dismayed:'surprise', disillusioned:'surprise',
  perplexed:'surprise', astonished:'surprise', 'awe-struck':'surprise', speechless:'surprise',
  astounded:'surprise', stimulated:'surprise', touched:'surprise',
  // joy
  joy:true, optimistic:'joy', trusting:'joy', peaceful:'joy', powerful:'joy', accepted:'joy',
  proud:'joy', interested:'joy', content:'joy', playful:'joy', cheerful:'joy', hopeful:'joy',
  inspired:'joy', open:'joy', thankful:'joy', loving:'joy', fulfilled:'joy', courageous:'joy',
  creative:'joy', respected:'joy', valued:'joy', successful:'joy', confident:'joy', curious:'joy',
  inquisitive:'joy', free:'joy', joyful:'joy', aroused:'joy', cheeky:'joy', excited:'joy',
  enthusiastic:'joy',
  // love
  love:true, affectionate:'love', longing:'love', desire:'love', tenderness:'love', sensitive:'love',
  fondness:'love', romantic:'love', sentimental:'love', attracted:'love', passion:'love',
  infatuation:'love', caring:'love', compassionate:'love', relieved:'love', satisfied:'love',
};

function emotionPrimary(term) {
  if (!term) return null;
  const t = term.toLowerCase().replace(/\s+/g, '_');
  const p = EMOTION_PRIMARY[t];
  if (p === true) return t;
  return p || null;
}

function emotionColor(term) {
  const p = emotionPrimary(term);
  return p ? EMOTION_COLOR[p] : '#8b949e';
}

const EDGE_COLOR = {
  leads_to:         '#ffa657',
  contains:         '#f78166',
  produces:         '#a371f7',
  precondition_for: '#8b949e',
  primary_character:'#7ee787',
  involves:         '#56d364',
  set_in:           '#e3b341',
  exercises:        '#bc8cff',
  rules_in_effect:  '#8b949e',
  applies_to:       '#ff7b72',
  contrasts_with:   '#6e7681',
  foreshadows:      '#d29922',
  threatens:        '#f85149',
  requires:         '#8b949e',
};
const DEFAULT_EDGE_COLOR = '#484f58';

const EDGE_WIDTH  = { leads_to:2.5, contains:2, produces:2, primary_character:1.8 };
const EDGE_DASH   = { contrasts_with:'6 4', precondition_for:'4 3', foreshadows:'5 3' };
const SPINE       = new Set(['leads_to','contains','produces']);

const NODE_R = { story:28, arc:28, scene:22, character:18, condition:18, location:18, object:18, rule:18 };

const byId = Object.fromEntries(NODES.map(n => [n.id, n]));

document.getElementById('stat-line').textContent =
  `${NODES.length} nodes · ${EDGES.length} edges`;

// ── SVG + zoom ────────────────────────────────────────────────────────────
const svg  = d3.select('#svg');
const root = svg.append('g');
const zoom = d3.zoom().scaleExtent([0.12, 4])
  .on('zoom', e => root.attr('transform', e.transform));
svg.call(zoom).on('dblclick.zoom', null);

function fitView() {
  const vw = svg.node().clientWidth, vh = svg.node().clientHeight;
  const scale = Math.min(vw / CANVAS_W, vh / CANVAS_H) * 0.88;
  const tx = (vw - CANVAS_W * scale) / 2, ty = (vh - CANVAS_H * scale) / 2;
  svg.transition().duration(420)
    .call(zoom.transform, d3.zoomIdentity.translate(tx, ty).scale(scale));
}

// ── Arrow markers ─────────────────────────────────────────────────────────
const defs = svg.append('defs');
const allEdgeTypes = [...new Set(Object.keys(EDGE_COLOR).concat(EDGES.map(e => e.type)))];
allEdgeTypes.forEach(type => {
  const color = EDGE_COLOR[type] || DEFAULT_EDGE_COLOR;
  defs.append('marker')
    .attr('id', 'arr-' + type)
    .attr('viewBox', '0 -5 10 10')
    .attr('refX', 1).attr('refY', 0)
    .attr('markerWidth', 6).attr('markerHeight', 6)
    .attr('orient', 'auto')
    .append('path').attr('d', 'M0,-5L10,0L0,5').attr('fill', color);
});

// ── Edge path ─────────────────────────────────────────────────────────────
function edgePath(e) {
  const s = byId[e.source], t = byId[e.target];
  if (!s || !t) return '';
  const ARROW_GAP = 8;
  const sr = NODE_R[s.type] || 18, tr = (NODE_R[t.type] || 18) + ARROW_GAP;
  const dx = t.x - s.x, dy = t.y - s.y;
  const dist = Math.sqrt(dx*dx + dy*dy) || 1;
  const spx = s.x + dx/dist * sr, spy = s.y + dy/dist * sr;
  const tpx = t.x - dx/dist * tr, tpy = t.y - dy/dist * tr;

  if (Math.abs(dy) < 30 && Math.abs(dx) > 50) {
    const h = 60 + Math.abs(dx) * 0.07;
    return `M${spx},${spy} C${spx},${spy-h} ${tpx},${tpy-h} ${tpx},${tpy}`;
  }
  const cy = Math.abs(dy) * 0.42;
  const sign = dy > 0 ? 1 : -1;
  return `M${spx},${spy} C${spx},${spy+sign*cy} ${tpx},${tpy-sign*cy} ${tpx},${tpy}`;
}

// ── Draw edges ────────────────────────────────────────────────────────────
const edgeSel = root.append('g').selectAll('path')
  .data(EDGES).join('path')
  .attr('class', 'edge')
  .attr('d', edgePath)
  .attr('stroke',         e => EDGE_COLOR[e.type] || DEFAULT_EDGE_COLOR)
  .attr('stroke-width',   e => EDGE_WIDTH[e.type] || 1.2)
  .attr('stroke-dasharray', e => EDGE_DASH[e.type] || null)
  .attr('stroke-opacity', e => SPINE.has(e.type) ? 0.7 : 0.35)
  .attr('marker-end',     e => `url(#arr-${e.type})`);

// ── Shape builder ─────────────────────────────────────────────────────────
d3.selection.prototype.attrs = function(map) {
  return Object.entries(map).reduce((sel, [k, v]) => sel.attr(k, v), this);
};

function sceneColor(node) {
  const st = node.attrs && node.attrs.scene_type;
  return SCENE_COLOR[st] || SCENE_COLOR._default;
}

function appendShape(sel, node) {
  const isScene = node.type === 'scene';
  const meta    = isScene ? { ...TYPE.character, ...sceneColor(node), shape: 'circle' } : (TYPE[node.type] || TYPE.object);
  const r       = NODE_R[node.type] || 18;
  const common  = { fill: meta.color, stroke: meta.stroke, 'stroke-width': 2 };

  switch (meta.shape) {
    case 'circle':
      sel.append('circle').attrs({ r, ...common }).attr('class','shape');
      break;
    case 'diamond': {
      const s = r * 1.25;
      sel.append('polygon')
        .attr('points', `0,${-s} ${s},0 0,${s} ${-s},0`)
        .attrs(common).attr('class','shape');
      break;
    }
    case 'hex': {
      const pts = d3.range(6).map(i => {
        const a = Math.PI/180*(60*i-30);
        return `${r*Math.cos(a)},${r*Math.sin(a)}`;
      }).join(' ');
      sel.append('polygon').attr('points', pts).attrs(common).attr('class','shape');
      break;
    }
    case 'star': {
      const outer = r, inner = r * 0.42;
      const pts = d3.range(10).map(i => {
        const a = Math.PI/5*i - Math.PI/2;
        const rad = i%2===0 ? outer : inner;
        return `${rad*Math.cos(a)},${rad*Math.sin(a)}`;
      }).join(' ');
      sel.append('polygon').attr('points', pts).attrs(common).attr('class','shape');
      break;
    }
  }
}

// ── Emotion split ring (scene nodes with character_state) ─────────────────
function appendEmotionRing(sel, node) {
  if (node.type !== 'scene' || !node.character_state) return;
  const r = (NODE_R['scene'] || 22) + 5;
  const cIn  = emotionColor(node.character_state && node.character_state.emotional);
  const cOut = emotionColor(node.character_state_after && node.character_state_after.emotional);
  // Left semicircle = entering emotion; right = exiting
  sel.append('path')
    .attr('d', `M 0,${-r} A ${r},${r} 0 0,0 0,${r}`)
    .attr('fill', 'none').attr('stroke', cIn)
    .attr('stroke-width', 3).attr('stroke-opacity', 0.85)
    .attr('pointer-events', 'none');
  sel.append('path')
    .attr('d', `M 0,${-r} A ${r},${r} 0 0,1 0,${r}`)
    .attr('fill', 'none').attr('stroke', cOut)
    .attr('stroke-width', 3).attr('stroke-opacity', 0.85)
    .attr('pointer-events', 'none');
}

// ── Draw nodes ────────────────────────────────────────────────────────────
const nodeGrps = root.append('g').selectAll('g')
  .data(NODES, d => d.id)
  .enter().append('g');

nodeGrps.each(function(d) {
  const sel = d3.select(this);
  sel.attr('class','node-g').attr('transform', `translate(${d.x},${d.y})`);
  appendShape(sel, d);
  appendEmotionRing(sel, d);
  const labelR = NODE_R[d.type] || 18;
  sel.append('text').attr('class','n-label')
    .attr('y', labelR + 15).text(d.label);
  sel.append('text').attr('class','n-sub')
    .attr('y', labelR + 26).text(d.type);
});

const nodeSel = root.selectAll('g.node-g');

// ── Interaction ───────────────────────────────────────────────────────────
let selected = null;

nodeSel.on('click', (e, d) => { e.stopPropagation(); selectNode(d); });
svg.on('click', () => { selected = null; clearSel(); hideDetail(); });

function selectNode(d) {
  selected = d;
  const neighbours = new Set([d.id]);
  EDGES.forEach(e => {
    if (e.source === d.id) neighbours.add(e.target);
    if (e.target === d.id) neighbours.add(e.source);
  });
  nodeSel
    .classed('sel', n => n.id === d.id)
    .classed('dim', n => !neighbours.has(n.id));
  edgeSel
    .attr('stroke-opacity', e =>
      e.source === d.id || e.target === d.id
        ? (SPINE.has(e.type) ? 0.95 : 0.75)
        : 0.06)
    .attr('stroke-width', e =>
      e.source === d.id || e.target === d.id
        ? (EDGE_WIDTH[e.type] || 1.2) * 1.6
        : EDGE_WIDTH[e.type] || 1.2);
  showDetail(d);
}

function clearSel() {
  nodeSel.classed('sel', false).classed('dim', false);
  edgeSel
    .attr('stroke-opacity', e => SPINE.has(e.type) ? 0.7 : 0.35)
    .attr('stroke-width',   e => EDGE_WIDTH[e.type] || 1.2);
}

// ── Sidebar ───────────────────────────────────────────────────────────────
function hideDetail() {
  document.getElementById('empty-state').style.display = '';
  document.getElementById('node-detail').style.display = 'none';
}

function sec(title, inner) {
  const div = document.createElement('div');
  div.className = 'sec';
  div.innerHTML = `<div class="sec-title">${title}</div>${inner}`;
  return div;
}

function pillHTML(nodeId) {
  const n = byId[nodeId];
  const isScene = n && n.type === 'scene';
  const c = n
    ? (isScene ? sceneColor(n).color : (TYPE[n.type] || TYPE.object).color)
    : '#8b949e';
  const label = n ? n.label : nodeId;
  return `<span class="pill" style="background:${c}22;color:${c};border-color:${c}55"
    data-id="${nodeId}" title="${nodeId}">${label}</span>`;
}

function showDetail(node) {
  document.getElementById('empty-state').style.display = 'none';
  document.getElementById('node-detail').style.display = '';

  const isScene = node.type === 'scene';
  const typeMeta = isScene ? { color: sceneColor(node).color } : (TYPE[node.type] || TYPE.object);
  const c = typeMeta.color;

  const badge = document.getElementById('sb-badge');
  badge.textContent = node.type;
  Object.assign(badge.style, {
    background:  c + '22',
    color:       c,
    border:      '1px solid ' + c + '66',
  });
  document.getElementById('sb-name').textContent = node.label;
  document.getElementById('sb-id').textContent   = node.id;

  const body = document.getElementById('sb-body');
  body.innerHTML = '';

  // Description
  if (node.description) {
    body.appendChild(sec('Description', `<p>${node.description}</p>`));
  }

  // Preconditions
  if (node.preconditions && node.preconditions.length) {
    const rows = node.preconditions.map(pc => {
      if (pc.source) {
        const src = byId[pc.source];
        return `<div class="pc-row">
          <div class="pc-src">${pc.source}</div>
          <div>outcome: <strong>${pc.outcome || '—'}</strong></div>
          ${src ? `<div style="margin-top:2px">${pillHTML(pc.source)}</div>` : ''}
        </div>`;
      }
      if (pc.condition) {
        return `<div class="pc-row"><div>${pc.condition}</div></div>`;
      }
      return `<div class="pc-row"><div>${JSON.stringify(pc)}</div></div>`;
    }).join('');
    body.appendChild(sec('Preconditions', rows));
  }

  // Emotional state (scenes)
  if (node.character_state || node.character_state_after) {
    const cs  = node.character_state       || {};
    const csa = node.character_state_after || {};
    const inColor  = emotionColor(cs.emotional);
    const outColor = emotionColor(csa.emotional);
    const chip = (label, color) =>
      `<span style="display:inline-block;padding:2px 10px;border-radius:10px;
        font-size:.68rem;font-family:'Courier New',monospace;font-weight:700;
        background:${color}22;color:${color};border:1px solid ${color}66">${label}</span>`;
    const transitionRow = `<div style="display:flex;align-items:center;gap:8px;margin-bottom:8px;flex-wrap:wrap">
      ${cs.emotional  ? chip(cs.emotional,  inColor)  : ''}
      <span style="color:#8b949e;font-size:.8rem">→</span>
      ${csa.emotional ? chip(csa.emotional, outColor) : ''}
    </div>`;
    const detailRows = [
      cs.expectation  ? `<div class="pc-row"><div style="color:#8b949e;font-size:.63rem;font-family:'Courier New',monospace;margin-bottom:2px">expectation</div><div>${cs.expectation}</div></div>` : '',
      cs.fear         ? `<div class="pc-row"><div style="color:#8b949e;font-size:.63rem;font-family:'Courier New',monospace;margin-bottom:2px">fear</div><div>${cs.fear}</div></div>` : '',
      csa.shift       ? `<div class="pc-row"><div style="color:#8b949e;font-size:.63rem;font-family:'Courier New',monospace;margin-bottom:2px">shift</div><div>${csa.shift}</div></div>` : '',
    ].join('');
    body.appendChild(sec('Emotional State', transitionRow + detailRows));
  }

  // Emotional arc (stories)
  if (node.emotional_arc && node.emotional_arc.length) {
    const rows = node.emotional_arc.map(entry => {
      const sceneNode = byId[entry.scene];
      const cs  = sceneNode && sceneNode.character_state;
      const csa = sceneNode && sceneNode.character_state_after;
      const inColor  = cs  ? emotionColor(cs.emotional)  : '#8b949e';
      const outColor = csa ? emotionColor(csa.emotional) : '#8b949e';
      const dot = (c) => `<span style="display:inline-block;width:8px;height:8px;border-radius:50%;background:${c};flex-shrink:0"></span>`;
      return `<div style="display:flex;gap:8px;align-items:flex-start;padding:6px 0;border-bottom:1px solid #21262d">
        <div style="display:flex;gap:3px;align-items:center;padding-top:2px;flex-shrink:0">${dot(inColor)}${dot(outColor)}</div>
        <div>
          <div style="font-size:.63rem;color:#79c0ff;font-family:'Courier New',monospace;margin-bottom:2px">${entry.scene}</div>
          <div style="font-size:.73rem;color:#c9d1d9;line-height:1.5">${entry.beat}</div>
        </div>
      </div>`;
    }).join('');
    body.appendChild(sec('Emotional Arc', rows));
  }

  // World change
  if (node.world_change && node.world_change.length) {
    const rows = node.world_change.map(wc =>
      `<div class="cond-row">
        <div class="cond-id">${wc.id || ''}</div>
        <div class="cond-desc">${wc.description || ''}</div>
      </div>`
    ).join('');
    body.appendChild(sec('World Change', rows));
  }

  // Scalar attributes
  const SKIP_ATTRS = new Set(['description', 'precondition_format']);
  const attrs = Object.entries(node.attrs || {}).filter(([k]) => !SKIP_ATTRS.has(k));
  if (attrs.length) {
    const rows = attrs.map(([k, v]) => {
      const valStr = Array.isArray(v)
        ? v.map(x => typeof x === 'object' ? (x.description || JSON.stringify(x)) : String(x)).join('; ')
        : typeof v === 'object'
          ? JSON.stringify(v)
          : String(v);
      return `<div class="attr-row">
        <span class="key">${k}</span>
        <span class="val">${valStr}</span>
      </div>`;
    }).join('');
    body.appendChild(sec('Attributes', rows));
  }

  // Condition: precondition_format
  if (node.attrs && node.attrs.precondition_format) {
    body.appendChild(sec('Precondition Format',
      `<p>${node.attrs.precondition_format}</p>`));
  }

  // Connections
  const outgoing = EDGES.filter(e => e.source === node.id);
  const incoming = EDGES.filter(e => e.target === node.id);
  if (outgoing.length || incoming.length) {
    const grouped = {};
    outgoing.forEach(e => (grouped[e.type] ??= []).push(e.target));
    incoming.forEach(e => (grouped['← ' + e.type] ??= []).push(e.source));
    const inner = Object.entries(grouped).map(([type, ids]) => {
      const pills = ids.map(pillHTML).join('');
      return `<div style="margin-bottom:8px">
        <div style="font-size:.6rem;color:#8b949e;font-family:'Courier New',monospace;margin-bottom:3px">${type}</div>
        <div>${pills}</div></div>`;
    }).join('');
    body.appendChild(sec('Connections', inner));
  }

  body.querySelectorAll('[data-id]').forEach(el => {
    el.addEventListener('click', () => {
      const n = byId[el.dataset.id];
      if (n) selectNode(n);
    });
  });
}

// ── Controls ──────────────────────────────────────────────────────────────
document.getElementById('z-in').onclick  = () => svg.transition().call(zoom.scaleBy, 1.4);
document.getElementById('z-out').onclick = () => svg.transition().call(zoom.scaleBy, 0.72);
document.getElementById('z-fit').onclick = fitView;

fitView();
</script>
</body>
</html>"""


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
