#!/usr/bin/env python3
"""
mermaid_graph.py — Generate a Mermaid flowchart from NSM universe front-matter only.

Reads every node file in a universe, extracts the JSON front-matter block,
and produces a Mermaid diagram that captures:
  - All nodes (styled by type)
  - All declared connections (follows_from, leads_to, contrasts_with,
    foreshadows, rules_in_effect, reached_from, objects_present, appears_in)
  - No prose — purely structural, derived from the graph layer.

Usage:
    python tools/mermaid_graph.py --universe career-compass
    python tools/mermaid_graph.py --universe career-compass --out docs/career-compass-graph.md
    python tools/mermaid_graph.py --universe career-compass --types scene,story
    python tools/mermaid_graph.py --universe career-compass --connections follows_from,contrasts_with

Non-negotiable rules observed:
  - Reads only JSON front-matter. Does not read prose sections.
  - No LLM calls.
  - Deterministic output for identical input.
"""

if __package__ in (None, ""):  # executed as a script: python tools/mermaid_graph.py
    # Re-enter through the package so relative imports work, then hand over.
    import runpy
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    runpy.run_module("tools.mermaid_graph", run_name="__main__")
    raise SystemExit(0)


import argparse
import json
import re
import sys
from pathlib import Path


# ── Connection rendering config ─────────────────────────────────────────────
# Maps connection type → (arrow_syntax, label)
# label=None means use the connection type name as-is in the arrow
CONN_STYLES: dict[str, tuple[str, str | None]] = {
    # connection type   arrow    label (shown on the rendered edge)
    "follows_from":    ("-->",    "precedes"),    # reversed: A follows_from B → B precedes A
    "leads_to":        ("-->",    "leads to"),
    "contrasts_with":  ("-.-",    "contrasts"),
    "foreshadows":     ("-..->",  "foreshadows"),
    "rules_in_effect": ("==>",    "governs"),
    "appears_in":      ("-->",    "appears in"),
    "reached_from":    ("-->",    "leads to"),   # reversed: A reached_from B → B leads to A
    "objects_present": ("-.-",    "present at"),
    "depends_on":      ("-->",    "depends on"),
    "scenes":          ("-->",    "exercises"),
    "rules":           ("==>",    "governs"),
}

# Node type → Mermaid shape template  (%s = label text)
NODE_SHAPES: dict[str, str] = {
    "story":     '(["%(label)s"])',    # stadium
    "scene":     '["%(label)s"]',      # rectangle
    "character": '("%(label)s")',      # round rect
    "location":  '>\"%(label)s\"]',    # asymmetric
    "object":    '["%(label)s"]',      # rectangle
    "rule":      '{"%(label)s"}',      # diamond
    "condition": '(("%(label)s"))',    # circle
    "arc":       '["%(label)s"]',      # rectangle
}

# CSS class per type
NODE_CLASSES: dict[str, str] = {
    "story":     "story",
    "scene":     "scene",
    "character": "character",
    "location":  "location",
    "object":    "object",
    "rule":      "rule",
    "condition": "condition",
    "arc":       "arc",
}

ADVERSARIAL_CLASS = "adversarial"

CLASS_DEFS = [
    "    classDef story     fill:#2563eb,color:#fff,stroke:#1d4ed8",
    "    classDef scene     fill:#16a34a,color:#fff,stroke:#15803d",
    "    classDef adversarial fill:#dc2626,color:#fff,stroke:#b91c1c",
    "    classDef character fill:#7c3aed,color:#fff,stroke:#6d28d9",
    "    classDef location  fill:#d97706,color:#fff,stroke:#b45309",
    "    classDef object    fill:#0891b2,color:#fff,stroke:#0e7490",
    "    classDef rule      fill:#be123c,color:#fff,stroke:#9f1239",
    "    classDef condition fill:#64748b,color:#fff,stroke:#475569",
    "    classDef arc       fill:#166534,color:#fff,stroke:#14532d",
]

# Connection types that cross FROM target TO source in the connection declaration
# (e.g., scene A declares follows_from=[B] means B→A causally, but we render A→B)
#
# rules_in_effect/rules: the RULE governs the scene/object that declares the
# field (CLAUDE.md rule #3, "Rules govern objects, not the reverse"; confirmed
# by real corpus data, e.g. object.job-matching.md's connections.rules) — the
# declaring node is the one governed, so this is reversed like follows_from.
#
# appears_in is NOT reversed: a character declares connections.appears_in and
# is the one that appears (nsm/_meta.py: "appears_in # character -> story/scene"),
# so the default (declaring node -> target) direction is already correct
# (BUG-C25).
REVERSED_CONNECTIONS = {"follows_from", "reached_from", "rules_in_effect", "rules"}


def safe_id(node_id: str) -> str:
    """Convert a node ID to a Mermaid-safe identifier (no dots, hyphens)."""
    return node_id.replace(".", "_").replace("-", "_")


def short_label(node_id: str, data: dict) -> str:
    """Build a concise display label from front-matter fields only."""
    parts = [node_id]
    raw_subtype = data.get("scene_type") or data.get("story_type") or data.get("arc_type", "")
    # scene_type may be a list (e.g. ['resolution', 'happy-path']) — normalise to string
    if isinstance(raw_subtype, list):
        subtype = ", ".join(raw_subtype)
    else:
        subtype = raw_subtype or ""
    if subtype:
        parts.append(f"({subtype})")
    return "\n".join(parts)


def read_universe(universe_path: Path) -> dict[str, dict]:
    """
    Read all node files in a universe directory, extract front-matter only.
    Returns {node_id: front_matter_dict}.
    """
    nodes: dict[str, dict] = {}
    pattern = universe_path.rglob("*.md")

    for md_file in sorted(pattern):
        text = md_file.read_text(encoding="utf-8")
        # Extract first ```json ... ``` block (the front-matter)
        match = re.search(r"```json\s*(.*?)```", text, re.DOTALL)
        if not match:
            continue
        try:
            data = json.loads(match.group(1))
        except json.JSONDecodeError:
            continue

        node_id = data.get("id", "")
        if not node_id or data.get("type") in ("universe", "meta", "module"):
            continue  # skip governance nodes

        nodes[node_id] = data

    return nodes


def build_mermaid(
    nodes: dict[str, dict],
    type_filter: list[str] | None = None,
    conn_filter: list[str] | None = None,
) -> str:
    """
    Build a complete Mermaid flowchart from node front-matter.

    Parameters
    ----------
    nodes : dict
        {node_id: front_matter_dict} from read_universe().
    type_filter : list[str] | None
        If given, only include nodes of these types (e.g. ['scene', 'story']).
    conn_filter : list[str] | None
        If given, only render these connection types.
    """
    lines: list[str] = ["graph TD", ""]

    # ── Class definitions ────────────────────────────────────────────────────
    lines += CLASS_DEFS
    lines.append("")

    # ── Determine which node IDs are in scope ────────────────────────────────
    if type_filter:
        in_scope = {nid for nid, d in nodes.items() if d.get("type") in type_filter}
    else:
        in_scope = set(nodes.keys())

    # ── Group by type for organised output ──────────────────────────────────
    type_order = ["story", "scene", "character", "location", "object", "rule", "condition", "arc"]
    by_type: dict[str, list[str]] = {}
    for nid in in_scope:
        t = nodes[nid].get("type", "unknown")
        by_type.setdefault(t, []).append(nid)

    # ── Emit node declarations ───────────────────────────────────────────────
    for t in type_order:
        nids = sorted(by_type.get(t, []))
        if not nids:
            continue
        lines.append(f"    %% ── {t.upper()} ──")
        for nid in nids:
            data = nodes[nid]
            label = short_label(nid, data)
            shape_template = NODE_SHAPES.get(t, '["%(label)s"]')
            # Escape double-quotes inside labels
            label_safe = label.replace('"', "'")
            shape = shape_template % {"label": label_safe}
            lines.append(f"    {safe_id(nid)}{shape}")
        lines.append("")

    # ── Emit edges ───────────────────────────────────────────────────────────
    lines.append("    %% ── EDGES (from front-matter connections only) ──")
    lines.append("")

    emitted: set[tuple[str, str, str]] = set()

    for nid in sorted(in_scope):
        data = nodes[nid]
        connections = data.get("connections") or {}
        if not isinstance(connections, dict):
            continue  # malformed shape — a diagram tool skips it, Pass 1 blocks it

        for conn_type, targets in connections.items():
            if not targets:
                continue
            if conn_filter and conn_type not in conn_filter:
                continue
            style_info = CONN_STYLES.get(conn_type)
            if not style_info:
                continue  # unknown connection type — skip silently

            arrow, label = style_info
            if not isinstance(targets, list):
                targets = [targets]

            for tgt in targets:
                # Only draw edges where both ends are in scope
                if tgt not in in_scope:
                    continue

                # Decide direction: some connections are declared on the target end
                if conn_type in REVERSED_CONNECTIONS:
                    src, dst = tgt, nid
                else:
                    src, dst = nid, tgt

                key = (src, dst, conn_type)
                if key in emitted:
                    continue
                emitted.add(key)

                src_id = safe_id(src)
                dst_id = safe_id(dst)

                if label:
                    lines.append(f"    {src_id} {arrow}|{label}| {dst_id}")
                else:
                    lines.append(f"    {src_id} {arrow} {dst_id}")

    lines.append("")

    # ── Also process non-connections fields that encode graph structure ───────
    # (objects declare scenes[], object.rules[]; stories declare scenes[])
    lines.append("    %% ── STRUCTURAL EDGES (scenes[], rules[] fields) ──")
    lines.append("")
    structural_emitted: set[tuple[str, str, str]] = set()

    for nid in sorted(in_scope):
        data = nodes[nid]
        t = data.get("type", "")

        if t == "object":
            obj_scenes = data.get("scenes") or []
            if not isinstance(obj_scenes, list):
                obj_scenes = [obj_scenes]  # a scalar is a one-item list (BUG-C21)
            for scene_id in obj_scenes:
                if scene_id in in_scope:
                    key = (nid, scene_id, "scenes")
                    if key not in structural_emitted:
                        structural_emitted.add(key)
                        lines.append(f"    {safe_id(nid)} ---|exercises| {safe_id(scene_id)}")
            obj_rules = data.get("rules") or []
            if not isinstance(obj_rules, list):
                obj_rules = [obj_rules]  # a scalar is a one-item list (BUG-C21)
            for rule_id in obj_rules:
                if rule_id in in_scope:
                    key = (nid, rule_id, "obj_rules")
                    if key not in structural_emitted:
                        structural_emitted.add(key)
                        lines.append(f"    {safe_id(rule_id)} ==>|governs| {safe_id(nid)}")

        if t == "story":
            story_scenes = data.get("scenes") or []
            if not isinstance(story_scenes, list):
                story_scenes = [story_scenes]  # a scalar is a one-item list (BUG-C21)
            for scene_id in story_scenes:
                if scene_id in in_scope:
                    key = (nid, scene_id, "story_scenes")
                    if key not in structural_emitted:
                        structural_emitted.add(key)
                        lines.append(f"    {safe_id(nid)} ---|contains| {safe_id(scene_id)}")

    lines.append("")

    # ── Class assignments ────────────────────────────────────────────────────
    lines.append("    %% ── CLASS ASSIGNMENTS ──")
    for nid in sorted(in_scope):
        data = nodes[nid]
        t = data.get("type", "unknown")
        raw_scene_type = data.get("scene_type", "")
        # scene_type may be a list — treat as adversarial if any value is "adversarial"
        if isinstance(raw_scene_type, list):
            is_adversarial = "adversarial" in raw_scene_type
        else:
            is_adversarial = raw_scene_type == "adversarial"
        # coverage_role (schema v1.10) is the modern, primary way to declare this —
        # scene_type is the legacy compound convention (BUG-C24: real corpus scenes
        # use coverage_role exclusively, so this check never fired for any of them).
        raw_coverage_role = data.get("coverage_role", "")
        if isinstance(raw_coverage_role, list):
            is_adversarial = is_adversarial or "adversarial" in raw_coverage_role
        else:
            is_adversarial = is_adversarial or raw_coverage_role == "adversarial"
        if t == "scene" and is_adversarial:
            css = ADVERSARIAL_CLASS
        else:
            css = NODE_CLASSES.get(t, t)
        lines.append(f"    class {safe_id(nid)} {css}")

    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate a Mermaid flowchart from NSM universe front-matter."
    )
    parser.add_argument(
        "--universe", "-u",
        required=True,
        help="Universe name (e.g. career-compass) or path to universe directory",
    )
    parser.add_argument(
        "--out", "-o",
        default=None,
        help="Output file path (default: print to stdout)",
    )
    parser.add_argument(
        "--types", "-t",
        default=None,
        help="Comma-separated node types to include (e.g. scene,story). Default: all.",
    )
    parser.add_argument(
        "--connections", "-c",
        default=None,
        help="Comma-separated connection types to render. Default: all known.",
    )
    parser.add_argument(
        "--wrap-md",
        action="store_true",
        default=False,
        help="Wrap output in a Markdown document with a title and code fence.",
    )
    args = parser.parse_args()

    # Resolve universe path
    here = Path(__file__).parent.parent  # repo root
    if Path(args.universe).exists():
        universe_path = Path(args.universe)
    else:
        universe_path = here / "universes" / args.universe
        if not universe_path.exists():
            print(f"ERROR: universe directory not found: {universe_path}", file=sys.stderr)
            sys.exit(1)

    type_filter = [t.strip() for t in args.types.split(",")] if args.types else None
    conn_filter = [c.strip() for c in args.connections.split(",")] if args.connections else None

    nodes = read_universe(universe_path)
    if not nodes:
        print(f"ERROR: no nodes found in {universe_path}", file=sys.stderr)
        sys.exit(1)

    mermaid_body = build_mermaid(nodes, type_filter=type_filter, conn_filter=conn_filter)

    if args.wrap_md:
        universe_name = universe_path.name
        header = f"# {universe_name} — NSM Graph (from front-matter only)\n\n"
        header += "_Generated by `tools/mermaid_graph.py`. "
        header += "Source: JSON front-matter blocks only — no prose read._\n\n"
        header += f"```mermaid\n"
        footer = "\n```\n"
        output = header + mermaid_body + footer
    else:
        output = mermaid_body

    if args.out:
        Path(args.out).write_text(output, encoding="utf-8")
        print(f"Written to {args.out}")
    else:
        print(output)


if __name__ == "__main__":
    main()
