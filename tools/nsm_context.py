#!/usr/bin/env python3
# Copyright (c) 2026 Marc Gardiner. All rights reserved.
# Proprietary and confidential. See LICENSE in the project root.
"""
tools/nsm_context.py — NSM authoring context export

Produces a structured context package for an authoring agent (LLM), sized for
system prompt injection. Replaces the retired --frontier flag on serialize.py.

The output contains four sections:
  1. Character State Continuity — last known entry/exit state per character
  2. Satisfiable World State — all world_change entries available as precondition sources
  3. Graph Gaps — stubs, missing world_change, prose preconditions, isolated stories
  4. Schema Quick Reference — required/optional fields per node type

Usage:
    python tools/nsm_context.py export --universe career-compass
    python tools/nsm_context.py export --universe career-compass --output ctx.md
    python tools/nsm_context.py export --path .untracked/chronium
    python tools/nsm_context.py export --universe career-compass --format json
"""
from __future__ import annotations

import argparse
import datetime
import json
import sys
from collections import deque
from pathlib import Path
from typing import Optional

_TOOLS_DIR = Path(__file__).resolve().parent
_NSM_DIR = _TOOLS_DIR.parent / "nsm"
for _p in (_NSM_DIR, _TOOLS_DIR):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from _node_io import load_nodes, NodeFile  # type: ignore
from _common import _get_story_scenes, _get_connections  # type: ignore

ROOT = Path(__file__).resolve().parent.parent
UNIVERSES = ROOT / "universes"

# ─── Schema quick reference ───────────────────────────────────────────────────

_SCHEMA_REF: dict[str, dict[str, list[str]]] = {
    "scene": {
        "required": ["id", "type", "primary_character", "location", "object", "status"],
        "key_optional": ["world_change", "preconditions", "character_state",
                         "character_state_after", "scene_type", "coverage_role",
                         "milestone", "tags"],
    },
    "story": {
        "required": ["id", "type", "status"],
        "key_optional": ["scenes", "character", "emotional_arc", "entry_conditions",
                         "success_criteria", "decision_log", "milestone", "tags"],
    },
    "character": {
        "required": ["id", "type", "status", "owned_by"],
        "key_optional": ["aliases", "tags"],
    },
    "location": {
        "required": ["id", "type", "status"],
        "key_optional": ["spine_function", "tags"],
    },
    "object": {
        "required": ["id", "type", "status"],
        "key_optional": ["outcomes", "exposes", "tags"],
    },
    "rule": {
        "required": ["id", "type", "status", "category", "assertion",
                     "applies_to", "review_frequency"],
        "key_optional": ["actant_roles", "tags"],
    },
    "condition": {
        "required": ["id", "type", "status", "assertion", "satisfied_by"],
        "key_optional": ["tags"],
    },
    "arc": {
        "required": ["id", "type", "status"],
        "key_optional": ["tags"],
    },
}


# ─── Story ordering ────────────────────────────────────────────────────────────

def _topo_sort_stories(stories: dict[str, NodeFile]) -> list[str]:
    """Return story IDs in topological order (follows_from edges define precedence)."""
    successors: dict[str, list[str]] = {sid: [] for sid in stories}
    in_degree: dict[str, int] = {sid: 0 for sid in stories}

    for sid, snode in stories.items():
        conns = _get_connections(snode.header)
        for ref in conns.get("follows_from", []):
            if ref in stories:
                successors[ref].append(sid)
                in_degree[sid] += 1
        for ref in conns.get("leads_to", []):
            if ref in stories:
                successors[sid].append(ref)
                in_degree[ref] += 1

    queue = deque(sorted(sid for sid, d in in_degree.items() if d == 0))
    result: list[str] = []
    while queue:
        n = queue.popleft()
        result.append(n)
        for m in sorted(successors.get(n, [])):
            in_degree[m] -= 1
            if in_degree[m] == 0:
                queue.append(m)

    remaining = sorted(set(stories) - set(result))
    return result + remaining


# ─── Section 1: Character state continuity ────────────────────────────────────

def _character_state_map(nodes: dict[str, NodeFile]) -> dict:
    """Build per-character scene sequence with entry/exit emotional states."""
    stories = {nid: n for nid, n in nodes.items() if n.node_type == "story"}
    scenes = {nid: n for nid, n in nodes.items() if n.node_type == "scene"}
    story_order = _topo_sort_stories(stories)

    # Assign (story_pos, scene_pos, story_id) to each scene — first occurrence wins.
    scene_position: dict[str, tuple[int, int, str]] = {}
    for s_pos, story_id in enumerate(story_order):
        story_node = stories[story_id]
        for sc_pos, scene_id in enumerate(_get_story_scenes(story_node.header)):
            if scene_id not in scene_position:
                scene_position[scene_id] = (s_pos, sc_pos, story_id)

    # Group scenes by character.
    char_scenes: dict[str, list[tuple]] = {}
    for scene_id, scene_node in scenes.items():
        if scene_node.header.get("status") == "stub":
            continue
        h = scene_node.header
        chars: list[str] = []
        if h.get("primary_character"):
            chars.append(h["primary_character"])
        for sc in h.get("secondary_characters", []):
            if isinstance(sc, str):
                chars.append(sc)

        entry = h.get("character_state")
        exit_ = h.get("character_state_after")
        pos = scene_position.get(scene_id, (999, 999, "—"))

        for char_id in chars:
            char_scenes.setdefault(char_id, []).append(
                (pos, scene_id, pos[2], entry, exit_)
            )

    result: dict[str, dict] = {}
    for char_id, entries in sorted(char_scenes.items()):
        entries.sort(key=lambda x: (x[0][0], x[0][1]))
        scenes_list = [
            {
                "scene": e[1],
                "story": e[2],
                "entry_state": e[3],
                "exit_state": e[4],
            }
            for e in entries
        ]
        last_exit = None
        last_exit_scene = None
        for e in reversed(entries):
            if e[4] is not None:
                last_exit = e[4]
                last_exit_scene = e[1]
                break
        result[char_id] = {
            "scenes": scenes_list,
            "latest_exit_state": last_exit,
            "latest_exit_scene": last_exit_scene,
            "scene_count": len(scenes_list),
        }
    return result


# ─── Section 2: Satisfiable world state ───────────────────────────────────────

def _world_state_map(nodes: dict[str, NodeFile]) -> list[dict]:
    """Collect all world_change outcomes (scenes) and named outcomes (objects)."""
    entries: list[dict] = []
    for nid, node in sorted(nodes.items()):
        if node.header.get("status") == "stub":
            continue
        if node.node_type == "scene":
            for wc in node.header.get("world_change", []) or []:
                if isinstance(wc, dict):
                    entries.append({
                        "source": nid,
                        "source_type": "scene",
                        "outcome": wc.get("id", ""),
                        "description": wc.get("description", ""),
                        "outcome_type": wc.get("outcome_type", ""),
                    })
        elif node.node_type == "object":
            for k, v in (node.header.get("outcomes", {}) or {}).items():
                entries.append({
                    "source": nid,
                    "source_type": "object",
                    "outcome": k,
                    "description": v if isinstance(v, str) else "",
                    "outcome_type": "",
                })
    return entries


# ─── Section 3: Graph gaps ────────────────────────────────────────────────────

def _graph_gaps(nodes: dict[str, NodeFile]) -> dict:
    """Identify stubs, scenes without world_change, prose preconditions, isolated stories."""
    stories = {nid: n for nid, n in nodes.items() if n.node_type == "story"}
    scenes = {nid: n for nid, n in nodes.items() if n.node_type == "scene"}
    active_scenes = {nid: n for nid, n in scenes.items()
                     if n.header.get("status") != "stub"}

    # Stub nodes referenced by non-stub nodes (foreshadows + story scenes[]).
    stubs_referenced: dict[str, list[str]] = {}
    for nid, node in nodes.items():
        if node.header.get("status") == "stub":
            continue
        conns = _get_connections(node.header)
        for ref in conns.get("foreshadows", []):
            target = nodes.get(ref)
            if target and target.header.get("status") == "stub":
                stubs_referenced.setdefault(ref, []).append(f"foreshadowed by {nid}")
        for ref in _get_story_scenes(node.header):
            target = nodes.get(ref)
            if target and target.header.get("status") == "stub":
                stubs_referenced.setdefault(ref, []).append(f"scene in {nid}")

    stub_list = [
        {"node": ref, "referenced_by": refs}
        for ref, refs in sorted(stubs_referenced.items())
    ]

    # Scenes that are typed precondition sources and lack world_change.
    precond_sources: set[str] = set()
    for scene_node in active_scenes.values():
        for p in scene_node.header.get("preconditions", []) or []:
            if isinstance(p, dict) and "source" in p and p["source"].startswith("scene."):
                precond_sources.add(p["source"])

    scenes_needed_missing_wc = [
        nid for nid, n in sorted(active_scenes.items())
        if not n.header.get("world_change") and nid in precond_sources
    ]

    scenes_without_wc = [
        nid for nid, n in sorted(active_scenes.items())
        if not n.header.get("world_change")
    ]

    # String (prose) preconditions — formalization candidates.
    prose_preconditions: list[dict] = []
    for nid, n in sorted(active_scenes.items()):
        for p in n.header.get("preconditions", []) or []:
            if isinstance(p, str) and p.strip():
                prose_preconditions.append({"scene": nid, "precondition": p})

    # Stories with no ordering connections (isolated from the story graph).
    isolated_stories: list[dict] = []
    for story_id, story_node in sorted(stories.items()):
        conns = _get_connections(story_node.header)
        if not conns.get("follows_from") and not conns.get("leads_to"):
            isolated_stories.append({
                "story": story_id,
                "status": story_node.header.get("status", "active"),
                "scene_count": len(_get_story_scenes(story_node.header)),
            })

    # Scenes that do not appear in any story.
    in_story: set[str] = set()
    for story_node in stories.values():
        for sc in _get_story_scenes(story_node.header):
            in_story.add(sc)
    orphan_scenes = sorted(nid for nid in scenes if nid not in in_story)

    return {
        "stub_nodes": stub_list,
        "scenes_without_world_change": scenes_without_wc,
        "scenes_needed_as_precond_sources_missing_wc": scenes_needed_missing_wc,
        "prose_preconditions": prose_preconditions,
        "isolated_stories": isolated_stories,
        "scenes_not_in_any_story": orphan_scenes,
    }


# ─── Formatters ───────────────────────────────────────────────────────────────

def _fmt_state(state: object) -> str:
    """Format a character_state dict or string as a compact display value."""
    if state is None:
        return "—"
    if isinstance(state, str):
        return state
    if isinstance(state, dict):
        emotional = state.get("emotional")
        return str(emotional) if emotional else str(state)
    return str(state)


def _render_markdown(
    universe_name: str,
    nodes: dict[str, NodeFile],
    char_map: dict,
    world_state: list[dict],
    gaps: dict,
) -> str:
    lines: list[str] = []
    universe_node = next((n for n in nodes.values() if n.node_type == "universe"), None)
    genre = universe_node.header.get("genre", "unknown") if universe_node else "unknown"
    n_stories = sum(1 for n in nodes.values() if n.node_type == "story")
    n_scenes = sum(1 for n in nodes.values() if n.node_type == "scene")
    n_chars = sum(1 for n in nodes.values() if n.node_type == "character")
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    lines += [
        f"# NSM Authoring Context — {universe_name} ({genre})",
        f"Generated: {now}",
        f"{n_stories} stories · {n_scenes} scenes · {n_chars} characters",
        "",
        "---",
        "",
    ]

    # ── Section 1: Character State Continuity ─────────────────────────────────
    lines += [
        "## 1. Character State Continuity",
        "",
        "*Last known emotional/motivational state per character across all authored scenes.*",
        "",
    ]
    if not char_map:
        lines.append("*(no character state data found)*")
    else:
        for char_id, data in sorted(char_map.items()):
            lines += [f"### {char_id}", f"*{data['scene_count']} scene(s)*", ""]
            if data["scenes"]:
                lines += [
                    "| Scene | Story | Entry (emotional) | Exit (emotional) |",
                    "|---|---|---|---|",
                ]
                for s in data["scenes"]:
                    lines.append(
                        f"| {s['scene']} | {s['story']} "
                        f"| {_fmt_state(s['entry_state'])} "
                        f"| {_fmt_state(s['exit_state'])} |"
                    )
            lines.append("")
            if data["latest_exit_state"] is not None:
                lines.append(
                    f"**Latest exit state:** `{_fmt_state(data['latest_exit_state'])}` "
                    f"— after `{data['latest_exit_scene']}`"
                )
            else:
                lines.append(
                    "**Latest exit state:** *(no character_state_after declared)*"
                )
            lines.append("")

    lines += ["---", ""]

    # ── Section 2: Satisfiable World State ────────────────────────────────────
    lines += [
        "## 2. Satisfiable World State",
        "",
        "*Typed preconditions can reference any `{source, outcome}` pair below.*",
        "",
    ]
    if not world_state:
        lines.append("*(no world_change or object outcomes declared)*")
    else:
        lines += [
            "| Source | Outcome | Description | Type |",
            "|---|---|---|---|",
        ]
        for e in world_state:
            otype = e["outcome_type"] or "—"
            desc = (e["description"] or "")[:80]
            lines.append(
                f"| `{e['source']}` | `{e['outcome']}` | {desc} | {otype} |"
            )
    lines += ["", "---", ""]

    # ── Section 3: Graph Gaps ─────────────────────────────────────────────────
    lines += ["## 3. Graph Gaps", ""]

    lines += ["### 3.1 Stub Nodes", ""]
    stubs = gaps["stub_nodes"]
    if stubs:
        lines += ["| Node | Referenced By |", "|---|---|"]
        for s in stubs:
            refs = "; ".join(s["referenced_by"])
            lines.append(f"| `{s['node']}` | {refs} |")
    else:
        lines.append("*(none)*")
    lines.append("")

    lines += ["### 3.2 Scenes Without `world_change`", ""]
    no_wc = gaps["scenes_without_world_change"]
    flagged = set(gaps["scenes_needed_as_precond_sources_missing_wc"])
    if no_wc:
        for nid in no_wc:
            note = " ← **needed as precondition source**" if nid in flagged else ""
            lines.append(f"- `{nid}`{note}")
    else:
        lines.append("*(all active scenes declare world_change)*")
    lines.append("")

    lines += ["### 3.3 Prose Preconditions (formalization candidates)", ""]
    prose = gaps["prose_preconditions"]
    if prose:
        for p in prose:
            lines.append(f'- `{p["scene"]}` → `"{p["precondition"]}"`')
    else:
        lines.append("*(none — all preconditions are typed)*")
    lines.append("")

    lines += ["### 3.4 Isolated Stories", ""]
    isolated = gaps["isolated_stories"]
    if isolated:
        lines += ["| Story | Status | Scenes |", "|---|---|---|"]
        for s in isolated:
            lines.append(f"| `{s['story']}` | {s['status']} | {s['scene_count']} |")
    else:
        lines.append("*(all stories have ordering connections)*")
    lines.append("")

    lines += ["### 3.5 Scenes Not in Any Story", ""]
    orphans = gaps["scenes_not_in_any_story"]
    if orphans:
        for nid in orphans:
            lines.append(f"- `{nid}`")
    else:
        lines.append("*(none)*")
    lines += ["", "---", ""]

    # ── Section 4: Schema Quick Reference ─────────────────────────────────────
    lines += [
        "## 4. Schema Quick Reference",
        "",
        "| Node type | Required fields | Key optional fields |",
        "|---|---|---|",
    ]
    for ntype, fields in _SCHEMA_REF.items():
        req = ", ".join(f"`{f}`" for f in fields["required"])
        opt = ", ".join(f"`{f}`" for f in fields["key_optional"])
        lines.append(f"| **{ntype}** | {req} | {opt} |")
    lines.append("")

    return "\n".join(lines)


def _render_json(
    universe_name: str,
    nodes: dict[str, NodeFile],
    char_map: dict,
    world_state: list[dict],
    gaps: dict,
) -> str:
    universe_node = next((n for n in nodes.values() if n.node_type == "universe"), None)
    genre = universe_node.header.get("genre", "unknown") if universe_node else "unknown"
    data = {
        "universe": universe_name,
        "genre": genre,
        "generated_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "character_state_continuity": char_map,
        "satisfiable_world_state": world_state,
        "graph_gaps": gaps,
        "schema_quick_reference": _SCHEMA_REF,
    }
    return json.dumps(data, ensure_ascii=False, indent=2)


# ─── Entry point ──────────────────────────────────────────────────────────────

def export_context(
    universe_dir: Path,
    universe_name: str,
    fmt: str = "md",
    output: Optional[Path] = None,
) -> None:
    if not universe_dir.exists():
        print(f"Error: universe directory not found: {universe_dir}", file=sys.stderr)
        sys.exit(1)

    nodes = load_nodes(universe_dir)
    if not nodes:
        print(f"Error: no nodes found in {universe_dir}", file=sys.stderr)
        sys.exit(1)

    char_map = _character_state_map(nodes)
    world_state = _world_state_map(nodes)
    gaps = _graph_gaps(nodes)

    if fmt == "json":
        text = _render_json(universe_name, nodes, char_map, world_state, gaps)
        ext = ".json"
    else:
        text = _render_markdown(universe_name, nodes, char_map, world_state, gaps)
        ext = ".md"

    dest = output or (universe_dir / f"{universe_name}.context{ext}")
    dest.write_text(text, encoding="utf-8")
    size_kb = len(text.encode("utf-8")) / 1024
    print(f"{universe_name}: context exported -> {dest} ({size_kb:.1f} KB)")


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="nsm_context",
        description="NSM authoring context export — produce a system-prompt-ready context package.",
    )
    sub = parser.add_subparsers(dest="command")

    exp = sub.add_parser("export", help="Export authoring context for a universe")
    grp = exp.add_mutually_exclusive_group()
    grp.add_argument("--universe", "-u", default=None,
                     help="Universe name under universes/")
    grp.add_argument("--path", "-p", default=None, type=Path,
                     help="Explicit universe directory path")
    exp.add_argument("--output", "-o", default=None, type=Path,
                     help="Output file path (default: {universe}.context.{ext} in universe dir)")
    exp.add_argument("--format", choices=["md", "json"], default="md", dest="fmt",
                     help="Output format: md (default) or json")

    args = parser.parse_args()
    if args.command != "export":
        parser.print_help()
        sys.exit(0)

    if args.path:
        universe_dir = args.path.resolve()
        universe_name = universe_dir.name
    elif args.universe:
        universe_dir = UNIVERSES / args.universe
        universe_name = args.universe
    else:
        exp.print_help()
        sys.exit(1)

    export_context(
        universe_dir=universe_dir,
        universe_name=universe_name,
        fmt=args.fmt,
        output=args.output,
    )


if __name__ == "__main__":
    main()
