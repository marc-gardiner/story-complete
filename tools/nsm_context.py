#!/usr/bin/env python3
# Copyright (c) 2026 Marc Gardiner. All rights reserved.
# SPDX-License-Identifier: LicenseRef-PolyForm-Internal-Use-1.0.0
# The engine is source-available for internal business use only.
# See LICENSE (engine) and docs/LICENSING.md (what each license covers).
"""
tools/nsm_context.py — NSM authoring context export and authoring guide generation

Two commands, two audiences.

`export` produces a structured context package for an authoring agent (LLM) working
on one universe, sized for system prompt injection. It describes where that universe
currently stands. The output contains four sections:
  1. Character State Continuity — last known entry/exit state per character
  2. Satisfiable World State — all world_change entries available as precondition sources
  3. Graph Gaps — stubs, missing world_change, prose preconditions, isolated stories
  4. Schema Quick Reference — required/optional fields per node type

`guide` produces the universe-independent authoring guide: the field reference a spec
repository ships to its authors. Every claim in it is derived from the meta files at
generation time, so it cannot drift from the schema without the drift check (BR-G10)
catching it. The render is deterministic — no timestamps — which is what makes
`guide --check` a usable CI gate.

Usage:
    python tools/nsm_context.py export --universe career-compass
    python tools/nsm_context.py export --universe career-compass --output ctx.md
    python tools/nsm_context.py export --path .untracked/chronium
    python tools/nsm_context.py export --universe career-compass --format json
    python tools/nsm_context.py guide                  # regenerate the committed guide
    python tools/nsm_context.py guide --check          # fail if the committed guide is stale
"""

from __future__ import annotations

if __package__ in (None, ""):  # executed as a script: python tools/nsm_context.py
    # Re-enter through the package so relative imports work, then hand over.
    import runpy
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    runpy.run_module("tools.nsm_context", run_name="__main__")
    raise SystemExit(0)


import argparse
import datetime
import functools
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

from nsm._node_io import load_nodes, NodeFile  # type: ignore
from nsm._common import (  # type: ignore
    _get_story_scenes, _get_connections, _load_yaml_sections, resolve_universes_dir,
    UniverseRootError, report_root_error, try_resolve_root,
)
# The one status predicate. This module used to ask `status == "stub"` in three places
# and disagree with the validator in all three: `participates` also excludes `draft`
# and `deprecated`, and _pass3_graph refuses to let a non-participating source satisfy
# a typed precondition — so the export was offering an authoring agent world state that
# Pass 3 would then block (BUG-01). _participation.py exists because this rule had been
# transcribed by hand into 28 places; this module was the 29th the BR-DP1 fix missed.
from nsm._participation import (  # type: ignore
    is_unauthored, node_status, participates, participating,
)

ROOT = Path(__file__).resolve().parent.parent

# A misconfigured universes_root must surface as a one-line error from the command
# the author actually ran, not as an import-time traceback. Defer the failure: hold
# it here, and let the subcommand report it (BR-G12).
#
# It was held and never read (BUG-10). `main()` went straight to `UNIVERSES / name`
# on None and raised `TypeError: unsupported operand type(s) for /` — the traceback
# the deferral exists to prevent, at exit 1 rather than the 2 that means "the engine
# is misconfigured". A deferral nothing reports is worse than no deferral.
UNIVERSES, UNIVERSES_ERROR = try_resolve_root()
META = ROOT / "nsm"
GUIDE_PATH = ROOT / "docs" / "AUTHORING-GUIDE.generated.md"

# Node types in the order an author meets them: the unit of test first, then the
# journey it sits in, then the entities it references, then the governance layer.
_NODE_TYPE_ORDER = [
    "scene", "story", "arc", "character", "location", "object",
    "rule", "condition", "eval_result", "universe",
]


# ─── Meta file access ─────────────────────────────────────────────────────────
#
# The meta files are the single source of truth. Nothing in this module restates
# a field name, an allowed value, or a rule that the meta files already declare —
# a restatement is a drift risk, and the whole point of the generated guide is that
# it cannot drift.

@functools.lru_cache(maxsize=None)
def _meta(name: str) -> dict:
    # Meta files are multi-section (--- delimited); _load_yaml_sections merges them.
    return _load_yaml_sections(META / name)


def _schema() -> dict:
    return _meta("meta.schema.yaml")


def _schema_ref() -> dict[str, dict[str, list[str]]]:
    """Required (Pass 1 blocking) and key optional fields per node type, from the schema."""
    schema = _schema()
    pass1 = schema.get("pass1_required", {})
    ref: dict[str, dict[str, list[str]]] = {}
    for ntype, spec in schema.get("node_types", {}).items():
        required = ["id", "type"] + list(pass1.get(ntype, []))
        optional = list((spec.get("optional_header_fields") or {}).keys())
        ref[ntype] = {"required": required, "key_optional": optional}
    return ref


# ─── Story ordering ────────────────────────────────────────────────────────────

def _topo_sort_stories(stories: dict[str, NodeFile]) -> list[str]:
    """Return story IDs in topological order (follows_from edges define precedence)."""
    successors: dict[str, list[str]] = {sid: [] for sid in stories}
    in_degree: dict[str, int] = {sid: 0 for sid in stories}

    for sid, snode in stories.items():
        conns = _get_connections(snode.header)
        for ref in conns.get("follows_from") or []:
            if ref in stories:
                successors[ref].append(sid)
                in_degree[sid] += 1
        for ref in conns.get("leads_to") or []:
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

    # Group scenes by character. Participation, not stub-ness: a retired scene's
    # character state is history, and offering it as current continuity would have an
    # author write against a state the live graph no longer reaches.
    char_scenes: dict[str, list[tuple]] = {}
    for scene_id, scene_node in scenes.items():
        if not participates(scene_node):
            continue
        h = scene_node.header
        chars: list[str] = []
        if h.get("primary_character"):
            chars.append(h["primary_character"])
        sc_field = h.get("secondary_characters")
        if isinstance(sc_field, list):
            # Guard the field's own shape, not just each element (BUG-C18): a
            # bare string here (a plausible authoring slip for a one-item list)
            # is itself `isinstance(sc, str)` once Python iterates its
            # characters, so guarding only the element let a string be shredded
            # into fabricated single-character "character" ids.
            for sc in sc_field:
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
    """Collect all world_change outcomes (scenes) and named outcomes (objects).

    Only from nodes the validator would accept as a precondition source. This section
    is read as *"typed preconditions can reference any pair below"*, so anything listed
    here that Pass 3 then rejects is the export telling an authoring agent to write
    something the merge gate will block (BUG-01).
    """
    entries: list[dict] = []
    for nid, node in sorted(nodes.items()):
        if not participates(node):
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
            outcomes = node.header.get("outcomes")
            if not isinstance(outcomes, dict):
                outcomes = {}
            for k, v in outcomes.items():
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
    active_scenes = participating(scenes)

    # Unauthored nodes referenced by participating ones (foreshadows + story scenes[]).
    # `is_unauthored`, not `not participates`: this list is a to-write list, and a
    # retired node is not something anyone is waiting on.
    stubs_referenced: dict[str, list[str]] = {}
    for nid, node in nodes.items():
        if not participates(node):
            continue
        conns = _get_connections(node.header)
        for ref in conns.get("foreshadows") or []:
            if is_unauthored(nodes.get(ref)):
                stubs_referenced.setdefault(ref, []).append(f"foreshadowed by {nid}")
        for ref in _get_story_scenes(node.header):
            if is_unauthored(nodes.get(ref)):
                stubs_referenced.setdefault(ref, []).append(f"scene in {nid}")

    stub_list = [
        {"node": ref, "referenced_by": refs}
        for ref, refs in sorted(stubs_referenced.items())
    ]

    # Scenes that are typed precondition sources and lack world_change.
    # `isinstance(..., str)` before `.startswith`: this tool runs on repos Pass 1 has
    # not cleaned — it is what an author reaches for *before* the universe validates —
    # so a header field may hold any type at all (BUG-25).
    precond_sources: set[str] = set()
    for scene_node in active_scenes.values():
        for p in scene_node.header.get("preconditions", []) or []:
            if not isinstance(p, dict):
                continue
            source = p.get("source")
            if isinstance(source, str) and source.startswith("scene."):
                precond_sources.add(source)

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
                "status": node_status(story_node),
                "scene_count": len(_get_story_scenes(story_node.header)),
            })

    # Scenes that do not appear in any story.
    # Over participating scenes only. Every other list in this function is; this one
    # iterated the raw dict, so a stub not yet placed in a story was reported as a gap
    # — which is the normal, expected state of a stub — and a retired scene was
    # reported as one it is nobody's job to close (BUG-24).
    in_story: set[str] = set()
    for story_node in stories.values():
        for sc in _get_story_scenes(story_node.header):
            in_story.add(sc)
    orphan_scenes = sorted(nid for nid in active_scenes if nid not in in_story)

    return {
        "stub_nodes": stub_list,
        "scenes_without_world_change": scenes_without_wc,
        "scenes_needed_as_precond_sources_missing_wc": scenes_needed_missing_wc,
        "prose_preconditions": prose_preconditions,
        "isolated_stories": isolated_stories,
        "scenes_not_in_any_story": orphan_scenes,
    }


# ─── Formatters ───────────────────────────────────────────────────────────────

def _utc_now() -> str:
    """The export's one clock reading, in one place.

    Every caller can pin it (`generated_at=`), which is what makes "the export is
    deterministic" a testable claim rather than a hopeful one: it was two `now()`
    calls at second resolution, so the determinism test passed whenever both exports
    landed in the same second and failed the rest of the time (BUG-29).
    """
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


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
    generated_at: Optional[str] = None,
) -> str:
    lines: list[str] = []
    universe_node = next((n for n in nodes.values() if n.node_type == "universe"), None)
    genre = universe_node.header.get("genre", "unknown") if universe_node else "unknown"
    n_stories = sum(1 for n in nodes.values() if n.node_type == "story")
    n_scenes = sum(1 for n in nodes.values() if n.node_type == "scene")
    n_chars = sum(1 for n in nodes.values() if n.node_type == "character")
    now = generated_at or _utc_now()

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
                        f"| {_oneline(_fmt_state(s['entry_state']))} "
                        f"| {_oneline(_fmt_state(s['exit_state']))} |"
                    )
            lines.append("")
            if data["latest_exit_state"] is not None:
                lines.append(
                    f"**Latest exit state:** `{_oneline(_fmt_state(data['latest_exit_state']))}` "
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
            # Every interpolated cell goes through _oneline: it escapes `|` and
            # collapses newlines, both of which are legal in a description and both
            # of which split the row into extra cells. The corrupted row is what an
            # authoring agent reads as its map of satisfiable world state (BUG-15).
            otype = _oneline(e["outcome_type"]) or "—"
            desc = _oneline(e["description"])[:80]
            lines.append(
                f"| `{_oneline(e['source'])}` | `{_oneline(e['outcome'])}` | "
                f"{desc} | {otype} |"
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
    for ntype, fields in _schema_ref().items():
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
    generated_at: Optional[str] = None,
) -> str:
    universe_node = next((n for n in nodes.values() if n.node_type == "universe"), None)
    genre = universe_node.header.get("genre", "unknown") if universe_node else "unknown"
    data = {
        "universe": universe_name,
        "genre": genre,
        "generated_at": generated_at or _utc_now(),
        "character_state_continuity": char_map,
        "satisfiable_world_state": world_state,
        "graph_gaps": gaps,
        "schema_quick_reference": _schema_ref(),
    }
    return json.dumps(data, ensure_ascii=False, indent=2)


# ─── Authoring guide ──────────────────────────────────────────────────────────

def _oneline(text: object) -> str:
    """Collapse a YAML folded/literal block into a single table-safe line."""
    if text is None:
        return ""
    s = " ".join(str(text).split())
    return s.replace("|", "\\|")


def _first_sentence(text: object) -> str:
    s = _oneline(text)
    head, sep, _ = s.partition(". ")
    return (head + ".") if sep else s


def render_guide() -> str:
    """Render the authoring guide from the meta files.

    Deterministic by construction: no timestamps, no universe content, no dict
    iteration that depends on anything but the meta files themselves. The drift
    check (BR-G10) depends on this — see tests/test_authoring_guide.py.
    """
    schema = _schema()
    conns = _meta("meta.connection-types.yaml")["connection_types"]
    taxonomy = _meta("meta.story-taxonomy.yaml")

    node_types = schema.get("node_types", {})
    pass1 = schema.get("pass1_required", {})
    pass1_warn = schema.get("pass1_warn_required", {})
    enums = schema.get("enum_values", {})

    L: list[str] = []

    L += [
        "# Story Complete — Authoring Guide",
        "",
        f"**Generated from schema v{schema['version']}.** Do not edit this file by hand.",
        "",
        "This is the authoritative field reference for authoring Story Complete nodes. Every",
        "statement below is derived from `nsm/meta.schema.yaml`, `nsm/meta.connection-types.yaml`,",
        "and `nsm/meta.story-taxonomy.yaml` at generation time — it cannot say something the",
        "schema does not. Regenerate with `python tools/nsm_context.py guide`.",
        "",
        "Do not infer a field or an allowed value from an existing node file. An existing node",
        "may predate the current schema. This guide is what the validator will actually enforce.",
        "",
        "---",
        "",
        "## How to Read This",
        "",
        "Every node is a markdown file: a JSON block in a fenced ```json code block, followed by",
        "free-form prose. The JSON is the graph layer — it is what the validator parses. The prose",
        "is the content layer — it is what humans and reasoning modules read.",
        "",
        "Fields come in three strengths:",
        "",
        "- **Required (blocking)** — Pass 1 fails the node if the field is absent. There is no override.",
        "- **Required (warning)** — Pass 1 warns. The node is structurally valid but incomplete; you can ship it and come back.",
        "- **Optional** — author it when it carries meaning. Several optional fields are what *enable* a quality check to run at all; a field's absence is often why a check is silent rather than why it passes.",
        "",
        "Below the JSON block, each node type has a **prose skeleton**: a set of `##` headings the",
        "schema names in `required_narrative_sections`, listed per node type below. Write them in the",
        "order given and use the heading text exactly — the tools that read prose match on the literal",
        "string, so `## Expected Outcomes` is a section and `## Expected outcomes` is not.",
        "",
        "These headings are the only part of this guide the validator does not currently enforce. No",
        "pass reads `required_narrative_sections`, so a node missing every one of them still passes.",
        "Read the list as the shape the node type is meant to fill, not as something you will be",
        "stopped on. For a scene the skeleton is load-bearing regardless: `## Setup` is the fixture,",
        "`## Expected Outcomes` is the assertion list, and `## When It Goes Wrong` is the adversarial",
        "case set — a scene missing them is missing its test, whether or not anything says so.",
        "",
        "---",
        "",
        "## Node Types",
        "",
    ]

    ordered = [t for t in _NODE_TYPE_ORDER if t in node_types]
    ordered += [t for t in node_types if t not in _NODE_TYPE_ORDER]

    for ntype in ordered:
        spec = node_types[ntype] or {}
        L += [f"### `{ntype}`", ""]
        if spec.get("description"):
            L += [_oneline(spec["description"]), ""]

        prefix = spec.get("prefix", f"{ntype}.")
        L += [f"**File:** `{prefix}{{kebab-case-name}}.md`", ""]

        blocking = list(pass1.get(ntype, []))
        if blocking:
            L += [
                "**Required — blocking at Pass 1:** "
                + ", ".join(f"`{f}`" for f in blocking)
                + f" (plus `id` and `type`).",
                "",
            ]
        else:
            L += ["**Required — blocking at Pass 1:** `id`, `type`.", ""]

        warning = list(pass1_warn.get(ntype, []))
        if warning:
            L += [
                "**Required — warning at Pass 1:** "
                + ", ".join(f"`{f}`" for f in warning)
                + ".",
                "",
            ]

        sections = list(spec.get("required_narrative_sections") or [])
        if sections:
            L += [
                "**Prose skeleton — not enforced by any pass:** "
                + ", ".join(f"`{s}`" for s in sections)
                + ".",
                "",
            ]

        optional = spec.get("optional_header_fields") or {}
        if optional:
            L += ["| Optional field | Type | What it declares |", "|---|---|---|"]
            for fname, fspec in optional.items():
                if isinstance(fspec, dict):
                    ftype = fspec.get("type", "")
                    desc = _oneline(fspec.get("description", ""))
                    values = fspec.get("values")
                    if values:
                        allowed = ", ".join(f"`{v}`" for v in values)
                        desc = f"{desc} Allowed: {allowed}." if desc else f"Allowed: {allowed}."
                else:
                    ftype, desc = "", _oneline(fspec)
                L.append(f"| `{fname}` | {ftype or '—'} | {desc or '—'} |")
            L.append("")

    L += ["---", "", "## Allowed Values", ""]
    L += ["| Field | Allowed values |", "|---|---|"]
    for ename, values in enums.items():
        L.append(f"| `{ename}` | " + ", ".join(f"`{v}`" for v in values) + " |")
    L.append("")

    L += [
        "---",
        "",
        "## Connections",
        "",
        "A connection is a typed claim, not a tag. The validator holds you to it. If you cannot",
        "say the sentence out loud about a pair of nodes, do not declare the edge.",
        "",
    ]
    for cname, cspec in conns.items():
        cspec = cspec or {}
        L += [f"### `{cname}`", ""]
        applies = cspec.get("applies_to") or []
        if applies:
            L.append("**Applies to:** " + ", ".join(f"`{a}`" for a in applies) + "  ")
        if cspec.get("direction"):
            L.append(f"**Direction:** {_oneline(cspec['direction'])}")
        L.append("")
        if cspec.get("description"):
            L += [_oneline(cspec["description"]), ""]
        if cspec.get("integrity_rule"):
            L += [f"**The validator checks:** {_oneline(cspec['integrity_rule'])}", ""]
        if cspec.get("anti_pattern"):
            L += [f"**Anti-pattern:** {_oneline(cspec['anti_pattern'])}", ""]

    L += ["---", "", "## Story Types", ""]
    L += ["| `story_type` | What it models | INVEST gate |", "|---|---|---|"]
    for sname, sspec in (taxonomy.get("story_types") or {}).items():
        sspec = sspec or {}
        L.append(
            f"| `{sname}` | {_first_sentence(sspec.get('description'))} "
            f"| {sspec.get('invest_gate', '—')} |"
        )
    L.append("")

    L += [
        "## Scene Types",
        "",
        "`scene_type` is the scene's **structural position** in its story.",
        "",
        "| `scene_type` | What it models |",
        "|---|---|",
    ]
    legacy: list[tuple[str, dict]] = []
    for sname, sspec in (taxonomy.get("scene_types") or {}).items():
        sspec = sspec or {}
        if sspec.get("status") == "legacy":
            legacy.append((sname, sspec))
            continue
        L.append(f"| `{sname}` | {_first_sentence(sspec.get('description'))} |")
    L.append("")

    L += [
        "## Coverage Roles",
        "",
        "`coverage_role` is what the scene **proves** — orthogonal to where it sits. A scene can be",
        "structurally a `resolution` and prove the `happy-path`; another can be `standard` and prove",
        "an `adversarial` case. The INVEST V and T checks and the object adversarial-coverage check",
        "read this field.",
        "",
        "| `coverage_role` | What the scene proves |",
        "|---|---|",
    ]
    _ROLE_MEANING = {
        "happy-path": "The success case — the capability working as intended. Satisfies INVEST V (Valuable).",
        "adversarial": "A specified failure mode. Satisfies INVEST T (Testable) and object adversarial coverage.",
        "edge-case": "A boundary condition — valid, but at the limit of the specified behaviour.",
        "discovery": "The character learning something about the world or the product.",
        "decision": "The character making a choice that changes what follows.",
    }
    for role in enums.get("coverage_role", []):
        L.append(f"| `{role}` | {_ROLE_MEANING.get(role, '—')} |")
    L.append("")

    if legacy:
        L += [
            "**Deprecated:** the values "
            + ", ".join(f"`{n}`" for n, _ in legacy)
            + " were once carried inside a compound `scene_type` array. The validator still honours",
            "that convention so pre-v1.10 nodes keep validating, but new scenes must use `coverage_role`.",
            "",
        ]

    L += [
        "---",
        "",
        "## What the Validator Will Catch",
        "",
        "The integrity rules below are the structural claims the graph enforces. A `blocking` rule",
        "means the model is broken and the finding cannot be overridden. A `warning` is a question",
        "worth answering, not a verdict.",
        "",
    ]
    rules = schema.get("integrity_rules") or []
    for severity, heading in (("blocking", "Blocking"), ("warning", "Warning")):
        matching = [r for r in rules if (r or {}).get("severity") == severity]
        if not matching:
            continue
        L += [f"### {heading}", "", "| Rule | What it means |", "|---|---|"]
        for r in matching:
            L.append(f"| `{r.get('rule')}` | {_oneline(r.get('description'))} |")
        L.append("")

    other = [
        r for r in rules
        if (r or {}).get("severity") not in ("blocking", "warning")
    ]
    if other:
        L += ["### Informational", "", "| Rule | What it means |", "|---|---|"]
        for r in other:
            L.append(f"| `{r.get('rule')}` | {_oneline(r.get('description'))} |")
        L.append("")

    L += [
        "---",
        "",
        "Regenerate this file with `python tools/nsm_context.py guide`. The drift check",
        "(`guide --check`, BR-G10) fails CI when it is stale.",
        "",
    ]

    return "\n".join(L)


def write_guide(output: Optional[Path] = None, check: bool = False) -> int:
    dest = output or GUIDE_PATH
    rendered = render_guide()

    if check:
        if not dest.exists():
            print(f"FAIL: {dest} does not exist — run: python tools/nsm_context.py guide",
                  file=sys.stderr)
            return 1
        if dest.read_text(encoding="utf-8") != rendered:
            print(
                f"FAIL: {dest} is stale — it no longer matches the meta files it derives from.\n"
                f"Regenerate it with: python tools/nsm_context.py guide",
                file=sys.stderr,
            )
            return 1
        print(f"OK: {dest.name} is current with schema v{_schema()['version']}")
        return 0

    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(rendered, encoding="utf-8")
    size_kb = len(rendered.encode("utf-8")) / 1024
    print(f"authoring guide -> {dest} ({size_kb:.1f} KB, schema v{_schema()['version']})")
    return 0


# ─── Entry point ──────────────────────────────────────────────────────────────

def export_context(
    universe_dir: Path,
    universe_name: str,
    fmt: str = "md",
    output: Optional[Path] = None,
    generated_at: Optional[str] = None,
) -> None:
    """Write the authoring context package for a universe.

    `generated_at` pins the one clock reading in the output. Everything else is a pure
    function of the universe, which is what lets two runs be diffed (BUG-29).
    """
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
        text = _render_json(universe_name, nodes, char_map, world_state, gaps,
                            generated_at=generated_at)
        ext = ".json"
    else:
        text = _render_markdown(universe_name, nodes, char_map, world_state, gaps,
                                generated_at=generated_at)
        ext = ".md"

    # Beside the universe directory, never inside it (BUG-28). `load_nodes` rglobs the
    # directory for `*.md`, and `_infer_type_from_filename` claims any file whose name
    # starts with a type prefix — so a universe directory named `scene` produced
    # `scene.context.md`, which the parser claimed as a node, found no header in, and
    # blocked Pass 1 on permanently (BR-S18). Harmless for every current universe name
    # and reachable through `--path` against a consuming repo's layout, which is
    # exactly the kind of latent trap that only fires in someone else's repo.
    dest = output or (universe_dir.parent / f"{universe_name}.context{ext}")
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(text, encoding="utf-8")
    size_kb = len(text.encode("utf-8")) / 1024
    print(f"{universe_name}: context exported -> {dest} ({size_kb:.1f} KB)")


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="nsm_context",
        description="NSM authoring context export and schema-derived authoring guide generation.",
    )
    # Reported here as well as by nsm-validate because the hooks reach the engine
    # through this command (BR-G12): when a hook and the gate disagree, the first
    # question is which engine each one is running, and it has to be answerable.
    from nsm._version import version_string
    parser.add_argument(
        "--version",
        action="version",
        version=version_string("nsm-context"),
        help="Report the engine version and the schema version it enforces",
    )
    sub = parser.add_subparsers(dest="command")

    gd = sub.add_parser(
        "guide",
        help="Generate the schema-derived authoring guide (docs/AUTHORING-GUIDE.generated.md)",
    )
    gd.add_argument("--output", "-o", default=None, type=Path,
                    help=f"Output file path (default: {GUIDE_PATH.relative_to(ROOT).as_posix()})")
    gd.add_argument("--check", action="store_true",
                    help="Do not write; exit non-zero if the committed guide is stale (BR-G10)")

    # The hooks' single source of truth for where the universes are (BR-G12).
    # Without this each hook re-derives the location from its own hardcoded copy of
    # the convention — which is the defect that started this: a `universes/` prefix
    # baked into the pre-commit grep matched nothing under a `universe/` layout, so
    # the hook checked no files and exited green.
    root_cmd = sub.add_parser(
        "root",
        help="Print the resolved universe root for this repository, or exit 2 with the reason",
    )
    # The pre-commit hook has to match the root against paths git reports relative to the
    # repo. It used `realpath --relative-to`, which BSD realpath (macOS) lacks, and fell
    # back to a guessed `universes` — verbatim the silent-green failure BR-G12 exists to
    # prevent (BUG-A17). The engine already knows the root, so it answers this too.
    root_cmd.add_argument(
        "--relative-to", default=None, type=Path, metavar="DIR",
        help="Print the root as a '/'-separated path relative to DIR (e.g. the git "
             "toplevel); exit 2 if it is not inside DIR",
    )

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

    if args.command == "guide":
        sys.exit(write_guide(output=args.output, check=args.check))

    if args.command == "root":
        try:
            root = resolve_universes_dir()
        except UniverseRootError as exc:
            # Exit 2, not 1: BR-G12 reserves 2 for "the root could not be resolved"
            # on every entry point, and 1 for "a universe failed validation".
            print(f"Error: {exc}", file=sys.stderr)
            sys.exit(2)
        if args.relative_to is None:
            print(root)
            sys.exit(0)
        base = args.relative_to.resolve()
        try:
            relative = root.resolve().relative_to(base)
        except ValueError:
            # Never a guess: a root that is not under DIR cannot be matched against
            # DIR-relative paths, and a hook that matches nothing exits green.
            print(f"Error: universe root {root} is not inside {base}", file=sys.stderr)
            sys.exit(2)
        print(relative.as_posix())  # "." when the root is DIR itself
        sys.exit(0)

    if args.command != "export":
        parser.print_help()
        sys.exit(0)

    if args.path:
        # --path bypasses root resolution entirely, so it works in a repo whose
        # config is broken — the same carve-out nsm-validate makes.
        universe_dir = args.path.resolve()
        universe_name = universe_dir.name
    elif args.universe:
        report_root_error(UNIVERSES_ERROR)  # BR-G12, exit 2 — see the deferral above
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
