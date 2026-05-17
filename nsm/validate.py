#!/usr/bin/env python3
# Copyright (c) 2026 Marc Gardiner. All rights reserved.
# Proprietary and confidential. See LICENSE in the project root.
"""
NSM Validator — Passes 1, 2, 3, 3L2 for Story Complete universes.

Usage:
    python nsm/validate.py                          # all universes
    python nsm/validate.py --universe three-pigs
    python nsm/validate.py --universe career-compass --as-of v1.1
    python nsm/validate.py --test                   # run regression fixture suite
"""

import argparse
import json
import re
import sys
from collections import Counter
from dataclasses import dataclass, replace as dc_replace
from pathlib import Path
from typing import Optional

try:
    import yaml
except ImportError:
    sys.exit("Error: PyYAML is required.  Install with:  pip install pyyaml")

# ─── Paths ───────────────────────────────────────────────────────────────────

REPO_ROOT          = Path(__file__).resolve().parent.parent
UNIVERSES_DIR = REPO_ROOT / "universes"
TEST_DIR           = Path(__file__).resolve().parent / "test"
NSM_DIR            = Path(__file__).resolve().parent

# ─── Schema constants ────────────────────────────────────────────────────────

VALID_STATUSES = {"stub", "draft", "active", "deprecated"}

TYPE_PREFIXES = {
    "character":     "character.",
    "location":      "location.",
    "object":        "object.",
    "scene":         "scene.",
    "story":         "story.",
    "arc":           "arc.",
    "rule":          "rule.",
    "condition":     "condition.",
    "eval_result":   "eval_result.",
    "universe": "universe.",
}

# Required fields enforced at Pass 1 per node type.
# Story is intentionally minimal — scenes may live in connections.scenes and
# the character field is not enforced at Pass 1 (several minimal test fixtures
# omit it to keep fixture scope narrow).
PASS1_REQUIRED: dict[str, list[str]] = {
    "scene":         ["primary_character", "location", "object", "status"],
    "story":         ["status"],
    "character":     ["status"],
    "location":      ["status"],
    "object":        ["status"],
    "rule":          ["status", "category", "assertion", "applies_to", "review_frequency"],
    "condition":     ["status", "assertion", "satisfied_by"],
    "eval_result":   ["scene_id", "run_date", "pass_rate", "threshold", "result"],
    "arc":           ["status"],
    "universe": ["status", "genre"],
}

VALID_RULE_CATEGORIES = {
    "performance", "security", "accessibility",
    "reliability", "scalability", "privacy", "physics",
}
VALID_REVIEW_FREQUENCIES = {
    "every-sprint", "every-release", "monthly",
    "on-architecture-change", "on-dependency-update", "on-world-change",
}


# ─── Data classes ────────────────────────────────────────────────────────────

@dataclass
class Issue:
    node_id:  str
    pass_num: int    # 1, 2, or 3
    field:    str
    severity: str    # "block" | "warn" | "inform"
    reason:   str


@dataclass
class NodeFile:
    path:      Path
    node_id:   str
    node_type: str
    header:    dict
    filename:  str    # basename only, e.g. "scene.foo.md"
    prose:     str = ""  # text after the closing ``` fence


# ─── Node parsing ────────────────────────────────────────────────────────────

_JSON_BLOCK_RE = re.compile(r"```json\s*\n(.*?)\n```", re.DOTALL)


def parse_node(path: Path) -> Optional[NodeFile]:
    """Extract the first ```json ... ``` header from a markdown node file."""
    try:
        text = path.read_text(encoding="utf-8")
    except OSError:
        return None
    m = _JSON_BLOCK_RE.search(text)
    if not m:
        return None
    try:
        header = json.loads(m.group(1))
    except json.JSONDecodeError:
        return None
    if not isinstance(header, dict):
        return None
    prose = text[m.end():].strip()
    return NodeFile(
        path=path,
        node_id=header.get("id", ""),
        node_type=header.get("type", ""),
        header=header,
        filename=path.name,
        prose=prose,
    )


def load_nodes(directory: Path, tag_filter: Optional[str] = None) -> dict[str, NodeFile]:
    """Load all .md node files from a directory tree, keyed by node ID."""
    nodes: dict[str, NodeFile] = {}
    for md in sorted(directory.rglob("*.md")):
        node = parse_node(md)
        if node is None or not node.node_id or not node.node_type:
            continue
        if tag_filter:
            tags = node.header.get("tags", [])
            if tag_filter not in tags:
                continue
        nodes[node.node_id] = node
    return nodes


# ─── Header field helpers ────────────────────────────────────────────────────

def _get_story_scenes(h: dict) -> list[str]:
    """Return the scenes list, checking both top-level and connections.scenes."""
    top = h.get("scenes")
    if top:
        return list(top)
    return list(h.get("connections", {}).get("scenes", []))


def _get_connections(h: dict) -> dict:
    return h.get("connections", {}) or {}


def _get_scene_types(h: dict) -> list[str]:
    """Normalise scene_type to a list (it may be a string or a list)."""
    st = h.get("scene_type")
    if st is None:
        return []
    return st if isinstance(st, list) else [st]


def _get_preconditions(h: dict) -> list:
    return h.get("preconditions", []) or []


def _get_rules_in_effect(h: dict) -> list[str]:
    return _get_connections(h).get("rules_in_effect", []) or []


def _get_depends_on(h: dict) -> list[str]:
    return list(h.get("depends_on") or []) + \
           list((_get_connections(h)).get("depends_on") or [])


def _get_outcome_ids(h: dict) -> tuple[list[str], dict]:
    wc_ids = [e.get("id") for e in (h.get("world_change") or []) if isinstance(e, dict)]
    obj_outcomes = h.get("outcomes") or {}
    return wc_ids, obj_outcomes


def _is_typed_precondition(p) -> bool:
    return isinstance(p, dict) and "source" in p and "outcome" in p


def _infer_type_from_filename(filename: str) -> Optional[str]:
    for t, prefix in TYPE_PREFIXES.items():
        if filename.startswith(prefix):
            return t
    return None


# ─── Variable injection ──────────────────────────────────────────────────────

_VAR_TOKEN_RE = re.compile(r"\{\{([a-zA-Z0-9_.]+)\}\}")


def _resolve_var_path(src, rest: list[str], nodes: dict[str, "NodeFile"]):
    """Traverse `rest` over `src`. If a segment lands on a string that is a
    known node ID and more segments remain, dereference it to that node's
    header and continue (the corpus chains IDs, e.g.
    secondary_characters.0.name → character node → its name)."""
    cur = src
    for seg in rest:
        if isinstance(cur, str) and cur in nodes:
            cur = nodes[cur].header
        if isinstance(cur, list):
            if not re.fullmatch(r"\d+", seg):
                return (False, None)
            idx = int(seg)
            if idx >= len(cur):
                return (False, None)
            cur = cur[idx]
        elif isinstance(cur, dict):
            if seg not in cur:
                return (False, None)
            cur = cur[seg]
        else:
            return (False, None)
    return (True, cur)


def _check_variable_injection(
    node: "NodeFile", nodes: dict[str, "NodeFile"]
) -> list[Issue]:
    """Deterministic {{scope.field}} resolution per meta.variable-injection.yaml.

    Emits a Pass 2 *warning* (not a block) for an unresolvable token. It is a
    warning rather than a merge gate because single-segment tokens are a
    legitimate authoring-placeholder convention and a hard block would be
    impractical against the existing corpus — see meta.variable-injection.yaml
    failure_behaviour.
    """
    issues: list[Issue] = []
    h = node.header
    crefs = h.get("context_refs", {}) or {}
    for tok in _VAR_TOKEN_RE.findall(node.prose):
        segs = tok.split(".")
        # Single-segment tokens are scene-local narrative placeholders, not
        # structured variables (the spec format is scope.field) — skip them.
        if len(segs) < 2:
            continue
        if len(segs) > 5:
            issues.append(Issue(
                node_id=node.node_id, pass_num=2, field="prose", severity="warn",
                reason=f"variable {{{{{tok}}}}} exceeds the 5-segment depth limit",
            ))
            continue
        scope, rest = segs[0], segs[1:]
        src = None
        if scope == "self":
            src = h
        elif scope == "character":
            ref = h.get("primary_character") or h.get("character")
            src = nodes[ref].header if ref in nodes else None
        elif scope == "primary_character":
            ref = h.get("primary_character")
            src = nodes[ref].header if ref in nodes else None
        elif scope == "secondary_characters":
            src, rest = h.get("secondary_characters", []), rest
        elif scope in ("location", "object"):
            ref = h.get(scope)
            src = nodes[ref].header if ref in nodes else None
        elif scope == "preconditions":
            src = h.get("preconditions", [])
        elif scope == "connections":
            src = h.get("connections", {})
        elif scope in crefs:
            ref = crefs[scope]
            src = nodes[ref].header if ref in nodes else None
        elif scope in h:
            src = {scope: h[scope]}
            rest = [scope] + rest
        if src is None:
            issues.append(Issue(
                node_id=node.node_id, pass_num=2, field="prose", severity="warn",
                reason=(
                    f"unresolved variable {{{{{tok}}}}}: scope '{scope}' is not "
                    f"available in {node.node_type} {node.node_id}"
                ),
            ))
            continue
        ok, _ = _resolve_var_path(src, rest, nodes)
        if not ok:
            issues.append(Issue(
                node_id=node.node_id, pass_num=2, field="prose", severity="warn",
                reason=(
                    f"unresolved variable {{{{{tok}}}}}: path does not resolve "
                    f"against the {scope} source"
                ),
            ))
    return issues


# ─── YAML loading helper ─────────────────────────────────────────────────────

def _load_yaml_sections_iter(path: Path):
    """Yield each valid dict parsed from a multi-section YAML file (--- delimited).
    Non-dict sections and sections with invalid YAML are silently skipped."""
    if not path.exists():
        return
    for chunk in re.split(r'^---\s*$', path.read_text(encoding="utf-8"), flags=re.MULTILINE):
        try:
            data = yaml.safe_load(chunk)
        except yaml.YAMLError:
            continue
        if isinstance(data, dict):
            yield data


def _load_yaml_sections(path: Path) -> dict:
    """Merge all YAML dict sections in a multi-section file (--- delimited).
    Last writer wins for duplicate top-level keys."""
    merged: dict = {}
    for data in _load_yaml_sections_iter(path):
        merged.update(data)
    return merged


# ─── Genre profile loading ───────────────────────────────────────────────────

_genre_profiles_cache: Optional[dict] = None


def _load_genre_profiles() -> dict:
    global _genre_profiles_cache
    if _genre_profiles_cache is None:
        data = _load_yaml_sections(NSM_DIR / "meta.genre-profiles.yaml")
        _genre_profiles_cache = data.get("genre_profiles", {})
    return _genre_profiles_cache


def _get_genre_profile(genre: str) -> dict:
    """Return the profile dict for the given genre name, or empty dict."""
    return _load_genre_profiles().get(genre, {})


_OVERRIDE_MAP: dict[str, Optional[str]] = {
    "suppressed": None, "warning": "warn", "blocking": "block"
}


def _apply_genre_override(default_severity: str, override: Optional[str]) -> Optional[str]:
    """Return effective severity after applying genre override. None = suppressed."""
    if not override:
        return default_severity
    return _OVERRIDE_MAP.get(override, default_severity)


# ─── Milestone helpers ────────────────────────────────────────────────────────

def _milestone_parts(s: str) -> list:
    """Split a milestone string into comparable parts."""
    s = s.strip().lstrip("vV")
    parts = []
    for p in re.split(r"[.\-]", s):
        try:
            parts.append((0, int(p)))
        except ValueError:
            parts.append((1, p.lower()))
    return parts


def _milestone_le(a: str, b: str) -> bool:
    """Return True if milestone a is less than or equal to milestone b."""
    return _milestone_parts(a) <= _milestone_parts(b)


def apply_milestone_filter(nodes: dict[str, NodeFile], as_of: str) -> dict[str, NodeFile]:
    """Return nodes with future-milestone nodes' status overridden to stub."""
    result: dict[str, NodeFile] = {}
    for nid, node in nodes.items():
        milestone = node.header.get("milestone")
        if milestone and not _milestone_le(str(milestone), as_of):
            new_header = {k: v for k, v in node.header.items()
                          if k not in ("world_change", "outcomes")}
            new_header["status"] = "stub"
            result[nid] = dc_replace(node, header=new_header)
        else:
            result[nid] = node
    return result


# ─── Pass 1: Schema conformance ──────────────────────────────────────────────
#
# run_pass1 iterates every node once and dispatches to a set of small,
# independently testable check helpers. Each helper takes the node identity
# plus the shared issues list and appends any Issue it finds. Helpers are pure
# with respect to validator state (they only read the node header) and do not
# short-circuit each other, preserving the original linear behaviour exactly.


def _p1_check_id_prefix(node_id: str, filename: str, issues: list[Issue]) -> None:
    """1a. ID prefix must match the type inferred from the filename."""
    inferred = _infer_type_from_filename(filename)
    if inferred:
        expected_prefix = TYPE_PREFIXES[inferred]
        if not node_id.startswith(expected_prefix):
            issues.append(Issue(
                node_id=node_id, pass_num=1, field="id", severity="block",
                reason=(
                    f"id '{node_id}' does not match expected prefix '{expected_prefix}' "
                    f"for a {inferred} node "
                    f"(prefix inferred from filename {filename})"
                ),
            ))


def _p1_check_status(node_id: str, h: dict, issues: list[Issue]) -> None:
    """1b/1c. Status must be in the allowed set; stub status emits a warn."""
    status = h.get("status")
    if status is not None and status not in VALID_STATUSES:
        issues.append(Issue(
            node_id=node_id, pass_num=1, field="status", severity="block",
            reason=(
                f"status value '{status}' is not in the allowed set: "
                f"{sorted(VALID_STATUSES)}"
            ),
        ))
    if status == "stub":
        issues.append(Issue(
            node_id=node_id, pass_num=1, field="status", severity="warn",
            reason=f"node {node_id} has status: stub — content not yet authored",
        ))


def _p1_check_pass_threshold(node_id: str, h: dict, issues: list[Issue]) -> None:
    """1d. pass_threshold must be a float in [0.0, 1.0] if present."""
    pt = h.get("pass_threshold")
    if pt is not None:
        try:
            pt_f = float(pt)
            if not (0.0 <= pt_f <= 1.0):
                raise ValueError
        except (TypeError, ValueError):
            issues.append(Issue(
                node_id=node_id, pass_num=1, field="pass_threshold", severity="block",
                reason=f"pass_threshold '{pt}' must be a float in [0.0, 1.0]",
            ))


def _p1_check_required_fields(node_id: str, ntype: str, h: dict, issues: list[Issue]) -> None:
    """1e. Required fields per node type must be present in the JSON header."""
    for rf in PASS1_REQUIRED.get(ntype, []):
        if rf not in h:
            issues.append(Issue(
                node_id=node_id, pass_num=1, field=rf, severity="block",
                reason=f"required field '{rf}' is absent from JSON header",
            ))


def _p1_check_rule_enums(node_id: str, h: dict, issues: list[Issue]) -> None:
    """1f. Rule-specific enum checks for category and review_frequency."""
    cat = h.get("category")
    if cat and cat not in VALID_RULE_CATEGORIES:
        issues.append(Issue(
            node_id=node_id, pass_num=1, field="category", severity="block",
            reason=(
                f"category value '{cat}' is not in the allowed set: "
                f"{sorted(VALID_RULE_CATEGORIES)}"
            ),
        ))
    rev = h.get("review_frequency")
    if rev and rev not in VALID_REVIEW_FREQUENCIES:
        issues.append(Issue(
            node_id=node_id, pass_num=1, field="review_frequency", severity="block",
            reason=(
                f"review_frequency value '{rev}' is not in the allowed set: "
                f"{sorted(VALID_REVIEW_FREQUENCIES)}"
            ),
        ))


def _p1_check_universe_genre(node_id: str, h: dict, issues: list[Issue]) -> None:
    """1g. Universe genre must be a registered profile."""
    genre = h.get("genre")
    if genre is not None:
        known = _load_genre_profiles()
        if known and genre not in known:
            issues.append(Issue(
                node_id=node_id, pass_num=1, field="genre", severity="block",
                reason=(
                    f"genre '{genre}' is not registered in meta.genre-profiles.yaml; "
                    f"known genres: {sorted(known.keys())}"
                ),
            ))


def run_pass1(nodes: dict[str, NodeFile]) -> list[Issue]:
    issues: list[Issue] = []

    for node_id, node in nodes.items():
        h        = node.header
        ntype    = node.node_type
        filename = node.filename

        _p1_check_id_prefix(node_id, filename, issues)
        _p1_check_status(node_id, h, issues)
        _p1_check_pass_threshold(node_id, h, issues)
        _p1_check_required_fields(node_id, ntype, h, issues)

        if ntype == "rule":
            _p1_check_rule_enums(node_id, h, issues)
        if ntype == "universe":
            _p1_check_universe_genre(node_id, h, issues)

    return issues


# ─── Pass 2: Reference resolution ────────────────────────────────────────────

def _p2_missing(issues: list[Issue], ref_id: str, nid: str, fld: str) -> None:
    """Append the canonical Pass 2 "referenced node does not exist" block."""
    issues.append(Issue(
        node_id=nid, pass_num=2, field=fld, severity="block",
        reason=f"referenced node '{ref_id}' does not exist in the universe",
    ))


def _p2_check_scene_refs(node_id: str, h: dict, nodes: dict[str, NodeFile],
                         issues: list[Issue]) -> None:
    """Scene primary/secondary character, location, and object references."""
    for fld in ("primary_character", "location", "object"):
        ref = h.get(fld)
        if ref and ref not in nodes:
            _p2_missing(issues, ref, node_id, fld)
    for ref in h.get("secondary_characters", []):
        if ref not in nodes:
            _p2_missing(issues, ref, node_id, "secondary_characters")


def _p2_check_story_refs(node_id: str, h: dict, status: str,
                         nodes: dict[str, NodeFile], issues: list[Issue]) -> None:
    """Story character reference and scene[] references (incl. stub policy)."""
    char_ref = h.get("character")
    if char_ref and char_ref not in nodes:
        _p2_missing(issues, char_ref, node_id, "character")

    for i, ref in enumerate(_get_story_scenes(h)):
        target = nodes.get(ref)
        if target is None:
            _p2_missing(issues, ref, node_id, f"scenes[{i}]")
            continue
        target_status = target.header.get("status", "active")
        if target_status == "stub":
            if status == "active":
                issues.append(Issue(
                    node_id=node_id, pass_num=2, field=f"scenes[{i}]",
                    severity="block",
                    reason=(
                        f"{ref} has status: stub; stub nodes may not appear "
                        f"in scenes[] of a story with status: active"
                    ),
                ))
            else:
                issues.append(Issue(
                    node_id=node_id, pass_num=2, field=f"scenes[{i}]",
                    severity="warn",
                    reason=(
                        f"{ref} has status: stub; stub in scenes[] of a "
                        f"draft story is permitted with a warning"
                    ),
                ))


def _p2_check_connection_refs(node_id: str, conns: dict,
                              nodes: dict[str, NodeFile], issues: list[Issue]) -> None:
    """Generic connection references shared by all node types."""
    for conn_key in ("follows_from", "leads_to", "contrasts_with",
                     "contradicts", "runs_parallel_to"):
        for ref in conns.get(conn_key, []):
            if ref not in nodes:
                _p2_missing(issues, ref, node_id, f"connections.{conn_key}")

    for ref in conns.get("rules_in_effect", []):
        if ref not in nodes:
            _p2_missing(issues, ref, node_id, "connections.rules_in_effect")

    # foreshadows — stub targets emit a warn, not a block
    for i, ref in enumerate(conns.get("foreshadows", [])):
        target = nodes.get(ref)
        if target is None:
            _p2_missing(issues, ref, node_id, f"connections.foreshadows[{i}]")
        elif target.header.get("status") == "stub":
            issues.append(Issue(
                node_id=node_id, pass_num=2, field=f"connections.foreshadows[{i}]",
                severity="warn",
                reason=(
                    f"referenced node '{ref}' has status: stub; "
                    f"foreshadows references are permitted for stub targets"
                ),
            ))


def _p2_check_object_refs(node_id: str, h: dict, conns: dict,
                          nodes: dict[str, NodeFile], issues: list[Issue]) -> None:
    """Object scenes, rules, and depends_on references."""
    for ref in conns.get("scenes", []):
        if ref not in nodes:
            _p2_missing(issues, ref, node_id, "connections.scenes")
    for ref in conns.get("rules", []):
        if ref not in nodes:
            _p2_missing(issues, ref, node_id, "connections.rules")
    for ref in _get_depends_on(h):
        if ref not in nodes:
            _p2_missing(issues, ref, node_id, "connections.depends_on")


def _p2_check_condition_refs(node_id: str, h: dict, conns: dict,
                             nodes: dict[str, NodeFile], issues: list[Issue]) -> None:
    """Condition satisfied_by references (header and connections forms)."""
    for ref in list(h.get("satisfied_by", []) or []) + list(conns.get("satisfied_by", []) or []):
        if ref not in nodes:
            _p2_missing(issues, ref, node_id, "satisfied_by")


def _p2_check_eval_result_refs(node_id: str, h: dict,
                               nodes: dict[str, NodeFile], issues: list[Issue]) -> None:
    """Eval result scene_id reference."""
    ref = h.get("scene_id")
    if ref and ref not in nodes:
        _p2_missing(issues, ref, node_id, "scene_id")


def run_pass2(nodes: dict[str, NodeFile], p1_issues: list[Issue]) -> list[Issue]:
    issues: list[Issue] = []
    p1_blocked = {i.node_id for i in p1_issues if i.severity == "block"}

    for node_id, node in nodes.items():
        if node_id in p1_blocked:
            continue
        h      = node.header
        ntype  = node.node_type
        status = h.get("status", "active")
        conns  = _get_connections(h)

        # Stub scenes have no reference obligations at all.
        if ntype == "scene":
            if status == "stub":
                continue
            _p2_check_scene_refs(node_id, h, nodes, issues)

        if ntype == "story":
            _p2_check_story_refs(node_id, h, status, nodes, issues)

        _p2_check_connection_refs(node_id, conns, nodes, issues)

        if ntype == "object":
            _p2_check_object_refs(node_id, h, conns, nodes, issues)

        # Rules: applies_to is informational metadata; coverage is checked in Pass 3.

        if ntype == "condition":
            _p2_check_condition_refs(node_id, h, conns, nodes, issues)

        if ntype == "eval_result":
            _p2_check_eval_result_refs(node_id, h, nodes, issues)

        # ── Variable injection resolution ────────────────────────────────────
        if status != "stub":
            issues.extend(_check_variable_injection(node, nodes))

    return issues


# ─── Pass 3: Semantic graph ───────────────────────────────────────────────────

def _get_story_predecessors(all_stories: dict[str, "NodeFile"]) -> dict[str, set]:
    """Build story-to-story predecessor map from leads_to and follows_from edges."""
    predecessors: dict[str, set] = {nid: set() for nid in all_stories}
    for story_id, story_node in all_stories.items():
        conns = _get_connections(story_node.header)
        for ref in conns.get("follows_from", []):
            if ref in all_stories:
                predecessors[story_id].add(ref)
        for ref in conns.get("leads_to", []):
            if ref in all_stories:
                predecessors.setdefault(ref, set()).add(story_id)
    return predecessors


def _p3_check_circular_follows_from(
    scenes: dict[str, NodeFile], issues: list[Issue]
) -> None:
    """3.1. Detect circular follows_from chains among active scenes."""
    ff_graph: dict[str, list[str]] = {
        nid: [r for r in _get_connections(n.header).get("follows_from", []) if r in scenes]
        for nid, n in scenes.items()
    }

    globally_visited: set[str] = set()
    reported_cycle_nodes: set[str] = set()

    def find_cycle(node: str, path: list[str], in_path: set[str]) -> Optional[list[str]]:
        if node in in_path:
            idx = path.index(node)
            return path[idx:] + [node]
        if node in globally_visited:
            return None
        in_path.add(node)
        path.append(node)
        for neighbor in ff_graph.get(node, []):
            result = find_cycle(neighbor, path, in_path)
            if result:
                path.pop()
                in_path.discard(node)
                return result
        path.pop()
        in_path.discard(node)
        globally_visited.add(node)
        return None

    for scene_id in sorted(scenes.keys()):
        if scene_id in globally_visited or scene_id in reported_cycle_nodes:
            continue
        cycle = find_cycle(scene_id, [], set())
        if cycle:
            entry = cycle[0]
            if entry not in reported_cycle_nodes:
                path_str = " → ".join(cycle)
                issues.append(Issue(
                    node_id=entry, pass_num=3,
                    field="connections.follows_from[0]", severity="block",
                    reason=f"circular follows_from chain detected: {path_str}",
                ))
            for n in cycle[:-1]:
                reported_cycle_nodes.add(n)
            globally_visited.update(cycle[:-1])


def _p3_check_unresolved_contradictions(
    scenes: dict[str, NodeFile], override_contradicts: Optional[str],
    issues: list[Issue]
) -> None:
    """3.2. Scenes with an unresolved contradicts connection are merge-blocked."""
    for nid, node in scenes.items():
        contradicts = _get_connections(node.header).get("contradicts", [])
        for ref in contradicts:
            if "resolution_note" not in node.header and override_contradicts:
                issues.append(Issue(
                    node_id=nid, pass_num=3,
                    field="connections.contradicts[0]", severity=override_contradicts,
                    reason=(
                        f"{nid} contradicts {ref} — contradiction is unresolved; "
                        f"both scenes must be reviewed; one must be corrected or a "
                        f"design decision must be documented and both scenes updated "
                        f"before either can merge"
                    ),
                ))


def _p3_check_typed_precondition_outcomes(
    nodes: dict[str, NodeFile], scenes: dict[str, NodeFile],
    override_precond: Optional[str], issues: list[Issue]
) -> None:
    """3.3. Typed preconditions must reference an outcome the source declares."""
    for nid, node in scenes.items():
        for i, p in enumerate(_get_preconditions(node.header)):
            if not _is_typed_precondition(p):
                continue
            source_id  = p["source"]
            outcome_id = p["outcome"]
            source_node = nodes.get(source_id)
            if source_node is None:
                continue  # Pass 2 caught the missing reference
            if source_node.header.get("status") == "stub":
                continue  # stub sources cannot satisfy typed preconditions
            source_h = source_node.header
            # Outcome IDs are canonically kebab-case (schema), but object
            # outcomes keys are snake_case so they remain {{self.outcomes.*}}
            # token-addressable (hyphens are not valid in a token). Bridge
            # the two spellings when resolving.
            _norm = lambda s: str(s).replace("-", "_")
            wc = source_h.get("world_change") or []
            if wc:
                declared = [e.get("id") for e in wc if isinstance(e, dict)]
                if _norm(outcome_id) not in {_norm(d) for d in declared} \
                        and override_precond:
                    issues.append(Issue(
                        node_id=nid, pass_num=3,
                        field=f"preconditions[{i}]", severity=override_precond,
                        reason=(
                            f"typed precondition references outcome \"{outcome_id}\" "
                            f"from {source_id}, but {source_id}.world_change[] does "
                            f"not contain an entry with id \"{outcome_id}\"; "
                            f"declared outcomes are: {declared}"
                        ),
                    ))
            else:
                obj_outcomes = source_h.get("outcomes") or {}
                if obj_outcomes \
                        and _norm(outcome_id) not in {_norm(k) for k in obj_outcomes} \
                        and override_precond:
                    issues.append(Issue(
                        node_id=nid, pass_num=3,
                        field=f"preconditions[{i}]", severity=override_precond,
                        reason=(
                            f"typed precondition references outcome \"{outcome_id}\" "
                            f"from {source_id}, but that node does not declare it "
                            f"in outcomes or world_change"
                        ),
                    ))


def _p3_check_orphaned_preconditions(
    nodes: dict[str, NodeFile], stories: dict[str, NodeFile],
    override_precond: Optional[str], issues: list[Issue]
) -> None:
    """3.4. A typed precondition sourcing from a scene that is not in the story
    chain before the consuming scene is unreachable."""
    for story_id, story_node in stories.items():
        story_scene_ids = _get_story_scenes(story_node.header)
        for i, scene_id in enumerate(story_scene_ids):
            scene_node = nodes.get(scene_id)
            if scene_node is None or scene_node.header.get("status") == "stub":
                continue
            for j, p in enumerate(_get_preconditions(scene_node.header)):
                if not _is_typed_precondition(p):
                    continue
                source_id = p["source"]
                if source_id.startswith("scene."):
                    prior = story_scene_ids[:i]
                    if source_id not in prior and override_precond:
                        issues.append(Issue(
                            node_id=scene_id, pass_num=3,
                            field=f"preconditions[{j}]", severity=override_precond,
                            reason=(
                                f"precondition source '{source_id}' is not reachable "
                                f"via {story_id} scene chain prior to {scene_id}; "
                                f"{source_id} is not in {story_id}.scenes[]"
                            ),
                        ))


def _p3_check_object_coverage(
    scenes: dict[str, NodeFile], objects: dict[str, NodeFile],
    has_active_stories: bool, issues: list[Issue]
) -> None:
    """3.5. Every top-level object must be exercised by at least one scene."""
    objects_exercised = {
        n.header.get("object")
        for n in scenes.values()
        if n.header.get("object")
    }
    # Dependency objects (referenced via depends_on) are support utilities,
    # not top-level capabilities; they are exempt from scene coverage.
    dependency_objects: set[str] = set()
    for obj_node in objects.values():
        dependency_objects.update(_get_depends_on(obj_node.header))

    for obj_id, obj_node in objects.items():
        if obj_id in dependency_objects:
            continue
        if obj_id not in objects_exercised:
            if has_active_stories:
                issues.append(Issue(
                    node_id=obj_id, pass_num=3,
                    field="connections.scenes", severity="block",
                    reason=f"{obj_id} is not exercised by any scene (every_object_has_scene rule)",
                ))
            else:
                issues.append(Issue(
                    node_id=obj_id, pass_num=3,
                    field="connections.scenes", severity="warn",
                    reason=(
                        f"{obj_id} is not referenced as the 'object' field of any "
                        f"scene in the universe — no eval coverage"
                    ),
                ))


def _p3_check_character_coverage(
    scenes: dict[str, NodeFile], stories: dict[str, NodeFile],
    characters: dict[str, NodeFile], issues: list[Issue]
) -> None:
    """3.6. A character must appear in at least one story (as 'character') OR in
    at least one scene (as primary_character or secondary_characters)."""
    chars_covered: set[str] = set()
    for story_node in stories.values():
        char = story_node.header.get("character")
        if char:
            chars_covered.add(char)
    for scene_node in scenes.values():
        pc = scene_node.header.get("primary_character")
        if pc:
            chars_covered.add(pc)
        for sc in (scene_node.header.get("secondary_characters") or []):
            chars_covered.add(sc)

    for char_id in characters:
        if char_id not in chars_covered:
            issues.append(Issue(
                node_id=char_id, pass_num=3,
                field="connections.appears_in", severity="warn",
                reason=(
                    f"{char_id} does not appear as 'character' in any story or as "
                    f"'primary_character'/'secondary_characters' in any scene "
                    f"— no narrative coverage"
                ),
            ))


def _p3_check_rule_coverage(
    scenes: dict[str, NodeFile], rules: dict[str, NodeFile],
    genre_rule_ids: Optional[set], issues: list[Issue]
) -> None:
    """3.7. Universe-local rules ∪ genre-level shared rules must each be
    exercised by at least one scene's rules_in_effect."""
    rules_exercised: set[str] = set()
    for scene_node in scenes.values():
        for ref in _get_rules_in_effect(scene_node.header):
            rules_exercised.add(ref)

    scoped_rule_ids = set(rules.keys()) | (genre_rule_ids or set())
    for rule_id in scoped_rule_ids:
        if rule_id not in rules_exercised:
            issues.append(Issue(
                node_id=rule_id, pass_num=3,
                field="applies_to", severity="warn",
                reason=(
                    f"{rule_id} does not appear in the 'connections.rules_in_effect' "
                    f"of any scene — rule is declared but never exercised; "
                    f"it cannot be empirically validated"
                ),
            ))


def _p3_check_invest(
    nodes: dict[str, NodeFile], stories: dict[str, NodeFile],
    override_adversarial: Optional[str], issues: list[Issue]
) -> None:
    """3.8. INVEST checks (gate: story.story_type must be declared)."""
    for story_id, story_node in stories.items():
        h = story_node.header
        story_type = h.get("story_type")
        if not story_type:
            continue  # INVEST only runs when story_type is declared

        story_scene_ids = _get_story_scenes(h)
        story_conns     = _get_connections(h)

        # Gather scene_types and adversarial coverage
        all_scene_types: list[str] = []
        has_adversarial_via_contrasts = False

        for sid in story_scene_ids:
            sn = nodes.get(sid)
            if sn and sn.header.get("status") != "stub":
                all_scene_types.extend(_get_scene_types(sn.header))
                for cref in _get_connections(sn.header).get("contrasts_with", []):
                    cnode = nodes.get(cref)
                    if cnode and "adversarial" in _get_scene_types(cnode.header):
                        has_adversarial_via_contrasts = True

        has_happy_path = "happy-path" in all_scene_types
        has_adversarial = "adversarial" in all_scene_types or has_adversarial_via_contrasts

        # INVEST I: non-empty follows_from → warn
        if story_conns.get("follows_from"):
            issues.append(Issue(
                node_id=story_id, pass_num=3,
                field="connections.follows_from", severity="warn",
                reason=(
                    "story has follows_from connections — verify that story "
                    "delivers standalone value if prior stories are deferred "
                    "(INVEST I criterion)"
                ),
            ))

        # INVEST V: no happy-path scene → warn
        if not has_happy_path:
            issues.append(Issue(
                node_id=story_id, pass_num=3,
                field="scenes[*].scene_type", severity="warn",
                reason=(
                    "story has no happy-path scene — the moment of value "
                    "delivery is unspecified (INVEST V criterion); "
                    "add a scene with scene_type: happy-path"
                ),
            ))

        # INVEST E: empty scenes → block
        if not story_scene_ids:
            issues.append(Issue(
                node_id=story_id, pass_num=3,
                field="scenes", severity="block",
                reason=(
                    "story has no scenes — cannot estimate or validate a story "
                    "with no scene specification (INVEST E criterion; also a "
                    "structural incompleteness)"
                ),
            ))

        # INVEST E: world_effects declared but empty → warn
        # Only fires when the field is explicitly present with an empty list.
        # Absent world_effects (key not declared) is not checked here.
        we = h.get("world_effects")
        if "world_effects" in h and not we:
            issues.append(Issue(
                node_id=story_id, pass_num=3,
                field="world_effects", severity="warn",
                reason=(
                    "story has no world_effects — definition of done is "
                    "unspecified (INVEST E criterion)"
                ),
            ))

        # INVEST S: > 7 scenes → warn
        if len(story_scene_ids) > 7:
            issues.append(Issue(
                node_id=story_id, pass_num=3,
                field="scenes", severity="warn",
                reason=(
                    f"story has {len(story_scene_ids)} scenes — stories with "
                    f"more than 7 scenes are candidates for decomposition "
                    f"(INVEST S criterion; use SPIDR to identify decomposition axes)"
                ),
            ))

        # INVEST T: no adversarial → severity controlled by genre override
        if not has_adversarial and override_adversarial:
            issues.append(Issue(
                node_id=story_id, pass_num=3,
                field="scenes[*].scene_type", severity=override_adversarial,
                reason=(
                    "story has no adversarial scene and no contrasts_with reference "
                    "to one — failure modes are unspecified; story cannot be "
                    "confirmed testable (INVEST T criterion)"
                ),
            ))


def _p3_check_spidr(
    nodes: dict[str, NodeFile], stories: dict[str, NodeFile],
    issues: list[Issue]
) -> None:
    """3.9. SPIDR checks (gate: story.story_type must be declared)."""
    for story_id, story_node in stories.items():
        if not story_node.header.get("story_type"):
            continue  # SPIDR only runs when story_type is declared
        story_scene_ids = _get_story_scenes(story_node.header)
        if not story_scene_ids:
            continue

        story_dims: list[str] = []   # ordered by discovery; deduped

        for scene_id in story_scene_ids:
            scene_node = nodes.get(scene_id)
            if scene_node is None or scene_node.header.get("status") == "stub":
                continue
            sh = scene_node.header

            # P: any rules_in_effect rule has escalation_threshold
            for rule_ref in _get_rules_in_effect(sh):
                rule_node = nodes.get(rule_ref)
                if rule_node and "escalation_threshold" in rule_node.header:
                    if "P" not in story_dims:
                        story_dims.append("P")
                    issues.append(Issue(
                        node_id=scene_id, pass_num=3,
                        field="connections.rules_in_effect", severity="inform",
                        reason=(
                            f"scene references quantitative rule {rule_ref} "
                            f"(escalation_threshold declared) — P dimension "
                            f"triggered; verify that performance and functional "
                            f"outcomes are specified in separate expected outcomes "
                            f"or separate scenes (SPIDR P dimension)"
                        ),
                    ))
                    break  # one inform per scene for P

            # I: scene's object has depends_on
            obj_ref  = sh.get("object")
            obj_node = nodes.get(obj_ref) if obj_ref else None
            if obj_node:
                obj_deps = _get_depends_on(obj_node.header)
                if obj_deps:
                    if "I" not in story_dims:
                        story_dims.append("I")
                    issues.append(Issue(
                        node_id=scene_id, pass_num=3,
                        field="object.connections.depends_on", severity="inform",
                        reason=(
                            f"scene's object declares depends_on — I dimension "
                            f"triggered; object has an interface dependency that may "
                            f"warrant splitting along the interface boundary "
                            f"(SPIDR I dimension)"
                        ),
                    ))

            # D: > 3 preconditions
            preconds = _get_preconditions(sh)
            if len(preconds) > 3:
                if "D" not in story_dims:
                    story_dims.append("D")
                issues.append(Issue(
                    node_id=scene_id, pass_num=3,
                    field="preconditions", severity="inform",
                    reason=(
                        f"scene has {len(preconds)} preconditions — D dimension "
                        f"triggered; scenes with more than 3 preconditions may be "
                        f"testing a data convergence scenario (SPIDR D dimension)"
                    ),
                ))

            # R: > 2 rules_in_effect
            scene_rules = _get_rules_in_effect(sh)
            if len(scene_rules) > 2:
                if "R" not in story_dims:
                    story_dims.append("R")
                issues.append(Issue(
                    node_id=scene_id, pass_num=3,
                    field="connections.rules_in_effect", severity="inform",
                    reason=(
                        f"scene references {len(scene_rules)} rules_in_effect — "
                        f"R dimension triggered; scenes with more than 2 active rules "
                        f"may be covering a rules/policy split scenario (SPIDR R dimension)"
                    ),
                ))

        # Story-level aggregate
        dim_count  = len(story_dims)
        dim_labels = ", ".join(story_dims)

        if dim_count == 1:
            issues.append(Issue(
                node_id=story_id, pass_num=3, field="scenes", severity="inform",
                reason=(
                    f"story triggers 1 SPIDR dimension ({dim_labels}) — "
                    f"splitting opportunity; no action required but splitting may "
                    f"improve delivery granularity (SPIDR 1-dimension inform)"
                ),
            ))
        elif dim_count == 2:
            issues.append(Issue(
                node_id=story_id, pass_num=3, field="scenes", severity="warn",
                reason=(
                    f"story triggers 2 SPIDR dimensions ({dim_labels}) — "
                    f"soft split signal; consider splitting this story by dimension "
                    f"before merge (SPIDR 2-dimension warn)"
                ),
            ))
        elif dim_count >= 3:
            issues.append(Issue(
                node_id=story_id, pass_num=3, field="scenes", severity="block",
                reason=(
                    f"story triggers {dim_count} SPIDR dimensions ({dim_labels}) — "
                    f"hard split block; story must be split by dimension before it "
                    f"can merge (SPIDR 3-dimension block)"
                ),
            ))


def _p3_check_greimas_undeclared_actant_role(
    nodes: dict[str, NodeFile], stories: dict[str, NodeFile],
    rules: dict[str, NodeFile], issues: list[Issue]
) -> None:
    """B1. Warn when a rule with actant_roles declared appears in a story's
    rules_in_effect but that story is absent from the actant_roles map."""
    warned: set[tuple[str, str]] = set()
    for story_id, story_node in stories.items():
        for scene_id in _get_story_scenes(story_node.header):
            scene_node = nodes.get(scene_id)
            if scene_node is None or scene_node.header.get("status") == "stub":
                continue
            for rule_ref in _get_rules_in_effect(scene_node.header):
                rule_node = rules.get(rule_ref)
                if rule_node is None:
                    continue
                actant_roles = rule_node.header.get("actant_roles") or {}
                if not actant_roles:
                    continue  # opt-in: no actant_roles → check suppressed
                if story_id in actant_roles:
                    continue
                key = (rule_ref, story_id)
                if key in warned:
                    continue
                warned.add(key)
                issues.append(Issue(
                    node_id=rule_ref, pass_num=3,
                    field="actant_roles", severity="warn",
                    reason=(
                        f"{rule_ref} appears in {scene_id}.rules_in_effect within "
                        f"story {story_id}, but {story_id} is absent from "
                        f"{rule_ref}.actant_roles — declare the actant role this "
                        f"rule plays in that story (greimas.undeclared-actant-role)"
                    ),
                ))


def _p3_check_greimas_opponent_mitigation(
    rules: dict[str, NodeFile], issues: list[Issue]
) -> None:
    """B2. Warn when a rule plays Opponent in any story but declares no mitigation."""
    for rule_id, rule_node in rules.items():
        actant_roles = rule_node.header.get("actant_roles") or {}
        if not actant_roles:
            continue
        opponent_stories = [sid for sid, role in actant_roles.items() if role == "Opponent"]
        if not opponent_stories:
            continue
        if "mitigation" in rule_node.header:
            continue
        issues.append(Issue(
            node_id=rule_id, pass_num=3,
            field="mitigation", severity="warn",
            reason=(
                f"{rule_id} plays Opponent in {opponent_stories} but declares no "
                f"mitigation field — a rule that acts as an obstacle should declare "
                f"how the narrative navigates the constraint "
                f"(greimas.opponent-without-mitigation)"
            ),
        ))


def _p3_check_signal_reaction_symmetry(
    nodes: dict[str, NodeFile], stories: dict[str, NodeFile],
    issues: list[Issue]
) -> None:
    """B4. Every story with a signal outcome must have a paired explanation outcome."""
    for story_id, story_node in stories.items():
        signal_scenes: list[str] = []
        has_explanation = False
        for scene_id in _get_story_scenes(story_node.header):
            scene_node = nodes.get(scene_id)
            if scene_node is None or scene_node.header.get("status") == "stub":
                continue
            for wc in (scene_node.header.get("world_change") or []):
                if not isinstance(wc, dict):
                    continue
                ot = wc.get("outcome_type")
                if ot == "signal":
                    if scene_id not in signal_scenes:
                        signal_scenes.append(scene_id)
                elif ot == "explanation":
                    has_explanation = True
        if signal_scenes and not has_explanation:
            issues.append(Issue(
                node_id=story_id, pass_num=3,
                field="scenes[*].world_change[].outcome_type", severity="warn",
                reason=(
                    f"{story_id} contains signal outcome(s) in {signal_scenes} but "
                    f"no scene in the story declares an explanation outcome — every "
                    f"signal must be paired with an explanation scene "
                    f"(cov.signal-reaction-symmetry)"
                ),
            ))


def _p3_check_genette_focalization(
    nodes: dict[str, NodeFile], scenes: dict[str, NodeFile],
    issues: list[Issue]
) -> None:
    """B5. Scene preconditions must not reference object outcomes absent from exposes."""
    _norm = lambda s: str(s).replace("-", "_")
    for scene_id, scene_node in scenes.items():
        for i, p in enumerate(_get_preconditions(scene_node.header)):
            if not _is_typed_precondition(p):
                continue
            source_id = p.get("source", "")
            if not source_id.startswith("object."):
                continue
            source_obj = nodes.get(source_id)
            if source_obj is None:
                continue
            exposes = source_obj.header.get("exposes")
            if not exposes:
                continue  # opt-in: no exposes → check suppressed
            outcome = p.get("outcome", "")
            if _norm(outcome) not in {_norm(e) for e in exposes}:
                issues.append(Issue(
                    node_id=scene_id, pass_num=3,
                    field=f"preconditions[{i}]", severity="warn",
                    reason=(
                        f"{scene_id} precondition references outcome '{outcome}' "
                        f"from {source_id}, but that outcome is not in "
                        f"{source_id}.exposes — the character cannot observe this "
                        f"outcome from their position in the story "
                        f"(genette.focalization-violation)"
                    ),
                ))


# Derived from meta.story-taxonomy.yaml proppian_spine.spine_position.
# Adversarial stories are suppressed (absent). Accessibility stories inherit
# the underlying type (absent — deferred until declared in the story header).
_PROPP_SPINE_POSITION: dict[str, int] = {
    "onboarding":   1,
    "migration":    1,
    "core-journey": 3,
    "recovery":     4,
}

# Derived from meta.story-taxonomy.yaml proppian_spine.functions ordinals.
# Used by B3b (location-transition-violation).
_PROPP_SPINE_FUNCTION_ORDINAL: dict[str, int] = {
    "lack":        1,
    "departure":   2,
    "acquisition": 3,
    "return":      4,
    "resolution":  5,
}


def _p3_check_propp_sequence(
    stories: dict[str, NodeFile],
    override_propp: Optional[str],
    issues: list[Issue],
) -> None:
    """B3. propp.sequence-violation — block when a follows_from predecessor
    has a higher Proppian spine ordinal than the current story."""
    if not override_propp:
        return  # genre-suppressed

    for story_id, story_node in stories.items():
        h = story_node.header
        story_type = h.get("story_type")
        if not story_type:
            continue

        story_pos = _PROPP_SPINE_POSITION.get(story_type)
        if story_pos is None:
            continue  # adversarial (suppressed) or accessibility (inherited)

        for pred_id in _get_connections(h).get("follows_from", []):
            pred_node = stories.get(pred_id)
            if pred_node is None:
                continue
            pred_type = pred_node.header.get("story_type")
            if not pred_type:
                continue
            pred_pos = _PROPP_SPINE_POSITION.get(pred_type)
            if pred_pos is None:
                continue

            if pred_pos > story_pos:
                issues.append(Issue(
                    node_id=story_id, pass_num=3,
                    field="connections.follows_from",
                    severity=override_propp,
                    reason=(
                        f"{story_id} ({story_type}, spine position {story_pos}) "
                        f"follows_from {pred_id} ({pred_type}, spine position "
                        f"{pred_pos}) — predecessor has a higher Proppian ordinal; "
                        f"the arc moves backward through the product value sequence "
                        f"(propp.sequence-violation)"
                    ),
                ))


def _p3_check_propp_location_transition(
    nodes: dict[str, NodeFile],
    stories: dict[str, NodeFile],
    override: Optional[str],
    issues: list[Issue],
) -> None:
    """B3b. propp.location-transition-violation — warn when a story's scene
    sequence visits a location with a lower Proppian spine ordinal than the
    preceding spine-annotated location (narrative genres only)."""
    if not override:
        return  # genre-suppressed or no universe genre

    for story_id, story_node in stories.items():
        scene_ids = story_node.header.get("scenes") or []
        prev_ordinal: Optional[int] = None
        prev_loc_id: Optional[str] = None
        prev_func: Optional[str] = None

        for scene_id in scene_ids:
            scene_node = nodes.get(scene_id)
            if scene_node is None or scene_node.node_type != "scene":
                continue

            loc_id = scene_node.header.get("location")
            if not loc_id:
                continue

            loc_node = nodes.get(loc_id)
            if loc_node is None:
                continue

            spine_func = loc_node.header.get("spine_function")
            if not spine_func:
                continue  # location carries no Proppian annotation — skip

            ordinal = _PROPP_SPINE_FUNCTION_ORDINAL.get(spine_func)
            if ordinal is None:
                continue

            if prev_ordinal is not None and ordinal < prev_ordinal:
                issues.append(Issue(
                    node_id=story_id, pass_num=3,
                    field="scenes[*].location",
                    severity=override,
                    reason=(
                        f"{story_id}: {scene_id} transitions from "
                        f"{prev_loc_id} (spine_function: {prev_func}, "
                        f"ordinal {prev_ordinal}) to {loc_id} "
                        f"(spine_function: {spine_func}, ordinal {ordinal})"
                        f" — location arc moves backward through the Proppian "
                        f"spine (propp.location-transition-violation)"
                    ),
                ))

            prev_ordinal = ordinal
            prev_loc_id = loc_id
            prev_func = spine_func


def _p3_check_propp_acquisition_outcome(
    nodes: dict[str, NodeFile],
    stories: dict[str, NodeFile],
    override: Optional[str],
    issues: list[Issue],
) -> None:
    """B3c. propp.acquisition-outcome-required — warn when a core-journey story
    contains no scene with outcome_type: signal in its world_change (product
    genres only)."""
    if not override:
        return  # genre-suppressed or no universe genre

    for story_id, story_node in stories.items():
        if story_node.header.get("story_type") != "core-journey":
            continue

        scene_ids = story_node.header.get("scenes") or []
        has_signal = False

        for scene_id in scene_ids:
            scene_node = nodes.get(scene_id)
            if scene_node is None or scene_node.node_type != "scene":
                continue
            for wc in (scene_node.header.get("world_change") or []):
                if isinstance(wc, dict) and wc.get("outcome_type") == "signal":
                    has_signal = True
                    break
            if has_signal:
                break

        if not has_signal:
            issues.append(Issue(
                node_id=story_id, pass_num=3,
                field="scenes[*].world_change[].outcome_type",
                severity=override,
                reason=(
                    f"{story_id} is a core-journey story but no scene declares "
                    f"a world_change outcome with outcome_type: signal — the "
                    f"primary value delivery must produce a signal outcome "
                    f"(propp.acquisition-outcome-required)"
                ),
            ))


def _p3_check_cross_story_coherence(
    nodes: dict[str, NodeFile], stories: dict[str, NodeFile],
    coherence_model: str, issues: list[Issue]
) -> None:
    """3.10. Cross-story coherence (continuous universes only)."""
    if coherence_model == "continuous" and len(stories) >= 2:
        all_active_scenes = {
            nid: n for nid, n in nodes.items()
            if n.node_type == "scene" and n.header.get("status") != "stub"
        }

        # 3.11a — Closed entry conditions
        # Collect world_change[].closes entries from all scenes
        closes_map: dict[str, str] = {}
        for scene_id, scene_node in all_active_scenes.items():
            for wc_entry in (scene_node.header.get("world_change") or []):
                if isinstance(wc_entry, dict):
                    closes_val = wc_entry.get("closes")
                    if closes_val:
                        closes_map[closes_val] = scene_id

        if closes_map:
            for story_id, story_node in stories.items():
                for i, ec in enumerate(story_node.header.get("entry_conditions") or []):
                    if not isinstance(ec, dict):
                        continue
                    condition_id = ec.get("condition_id")
                    if condition_id and condition_id in closes_map:
                        closing_scene = closes_map[condition_id]
                        issues.append(Issue(
                            node_id=story_id, pass_num=3,
                            field=f"entry_conditions[{i}]", severity="block",
                            reason=(
                                f"entry condition requires '{condition_id}' but "
                                f"{closing_scene} permanently closes it via "
                                f"world_change[].closes — this story cannot begin "
                                f"after {closing_scene} has executed "
                                f"(cross-story.closed-entry)"
                            ),
                        ))

        # 3.11b — Unreachable stories
        # A story with sourced entry conditions but no predecessor in the story
        # graph has no producer for its required world state.
        predecessors = _get_story_predecessors(stories)
        for story_id, story_node in stories.items():
            entry_conditions = story_node.header.get("entry_conditions") or []
            has_sourced = any(
                isinstance(ec, dict) and "source" in ec
                for ec in entry_conditions
            )
            if not has_sourced:
                continue
            if not predecessors.get(story_id):
                issues.append(Issue(
                    node_id=story_id, pass_num=3,
                    field="entry_conditions", severity="warn",
                    reason=(
                        f"{story_id} has sourced entry conditions but no predecessor "
                        f"story in the universe graph (no story leads_to or "
                        f"follows_from this story) — no story produces the required "
                        f"world state (cross-story.unreachable)"
                    ),
                ))


# run_pass3 partitions non-stub nodes by type and dispatches to a set of
# independently testable check helpers (mirroring run_pass1 / run_pass2).
# Each helper takes the shared node partitions plus resolved genre overrides
# and the shared issues list, appending any Issue it finds. Helpers do not
# short-circuit each other, preserving the original linear behaviour exactly.


def run_pass3(
    nodes: dict[str, NodeFile],
    genre_overrides: Optional[dict] = None,
    genre_rule_ids: Optional[set] = None,
    coherence_model: str = "",
) -> list[Issue]:
    issues: list[Issue] = []

    # Partition non-stub nodes by type
    active = lambda n: n.header.get("status") != "stub"
    # Stories that still reference unauthored stub scenes are deferred from
    # all per-story semantic checks (precondition reachability, INVEST/SPIDR,
    # scene_type coverage) until their scene chain is authored.
    _deferred_stories = _stub_tainted_story_ids(nodes)
    scenes     = {nid: n for nid, n in nodes.items() if n.node_type == "scene"     and active(n)}
    stories    = {nid: n for nid, n in nodes.items() if n.node_type == "story"
                  and active(n) and nid not in _deferred_stories}
    objects    = {nid: n for nid, n in nodes.items() if n.node_type == "object"    and active(n)}
    characters = {nid: n for nid, n in nodes.items() if n.node_type == "character" and active(n)}
    rules      = {nid: n for nid, n in nodes.items() if n.node_type == "rule"      and active(n)}

    has_active_stories = bool(stories)

    # Resolve all genre overrides up front so they are visible together
    _go = genre_overrides or {}
    _override_contradicts  = _apply_genre_override("block", _go.get("contradicts_unresolved"))
    _override_precond      = _apply_genre_override("block", _go.get("precondition_satisfiability"))
    _override_adversarial  = _apply_genre_override("warn",  _go.get("adversarial_scene_required"))
    _override_propp        = _apply_genre_override("block", _go.get("propp_sequence_check"))
    # B3b and B3c are opt-in per genre: default suppressed when key absent or no universe genre.
    _propp_loc_raw         = _go.get("propp_location_check", "suppressed")
    _override_propp_loc    = _apply_genre_override("warn", _propp_loc_raw) if coherence_model else None
    _propp_acq_raw         = _go.get("propp_acquisition_check", "suppressed")
    _override_propp_acq    = _apply_genre_override("warn", _propp_acq_raw) if coherence_model else None

    _p3_check_circular_follows_from(scenes, issues)
    _p3_check_unresolved_contradictions(scenes, _override_contradicts, issues)
    _p3_check_typed_precondition_outcomes(nodes, scenes, _override_precond, issues)
    _p3_check_orphaned_preconditions(nodes, stories, _override_precond, issues)
    _p3_check_object_coverage(scenes, objects, has_active_stories, issues)
    _p3_check_character_coverage(scenes, stories, characters, issues)
    _p3_check_rule_coverage(scenes, rules, genre_rule_ids, issues)
    _p3_check_invest(nodes, stories, _override_adversarial, issues)
    _p3_check_spidr(nodes, stories, issues)
    _p3_check_cross_story_coherence(nodes, stories, coherence_model, issues)
    _p3_check_propp_sequence(stories, _override_propp, issues)
    _p3_check_propp_location_transition(nodes, stories, _override_propp_loc, issues)
    _p3_check_propp_acquisition_outcome(nodes, stories, _override_propp_acq, issues)
    _p3_check_greimas_undeclared_actant_role(nodes, stories, rules, issues)
    _p3_check_greimas_opponent_mitigation(rules, issues)
    _p3_check_signal_reaction_symmetry(nodes, stories, issues)
    _p3_check_genette_focalization(nodes, scenes, issues)

    return issues


# ─── Pass 3L2: Universe fixture assertions ───────────────────────────────

def _traverse_field(header: dict, field_path: str):
    """Walk a dot-separated path in header. Returns the value or None."""
    current = header
    for part in field_path.split("."):
        if not isinstance(current, dict):
            return None
        current = current.get(part)
        if current is None:
            return None
    return current


def run_pass_3l2(nodes: dict[str, NodeFile]) -> list[Issue]:
    """
    Pass 3L2 — Universe Fixture Assertions.
    Loads the universe. node for this universe and executes each
    assertion in assertions[] against the live node files.
    """
    issues: list[Issue] = []

    universe_nodes = [n for n in nodes.values() if n.node_type == "universe"]
    if not universe_nodes:
        return issues  # no universe node — pass silently

    const_node = universe_nodes[0]
    assertions = const_node.header.get("assertions") or []

    stories = {nid: n for nid, n in nodes.items() if n.node_type == "story"}

    for assertion in assertions:
        if not isinstance(assertion, dict):
            continue
        atype = assertion.get("type", "")
        aid   = assertion.get("id", "unknown")
        field = f"assertion.{aid}"

        # ── all_reference ────────────────────────────────────────────────────
        if atype == "all_reference":
            for subj_id in (assertion.get("subjects") or []):
                subj_node = nodes.get(subj_id)
                if subj_node is None:
                    continue
                value = _traverse_field(subj_node.header, assertion.get("field", ""))
                target = assertion.get("target", "")
                if not isinstance(value, list) or target not in value:
                    issues.append(Issue(
                        node_id=subj_id, pass_num=32, field=field, severity="block",
                        reason=(
                            f"[{aid}] {subj_id}.{assertion.get('field')} does not "
                            f"contain required value '{target}'"
                        ),
                    ))

        # ── field_unique ─────────────────────────────────────────────────────
        elif atype == "field_unique":
            seen: dict = {}
            for subj_id in (assertion.get("subjects") or []):
                subj_node = nodes.get(subj_id)
                if subj_node is None:
                    continue
                val = _traverse_field(subj_node.header, assertion.get("field", ""))
                key = repr(val)
                if key in seen:
                    issues.append(Issue(
                        node_id=subj_id, pass_num=32, field=field, severity="block",
                        reason=(
                            f"[{aid}] field '{assertion.get('field')}' value "
                            f"{repr(val)} is not unique — also found on {seen[key]}"
                        ),
                    ))
                else:
                    seen[key] = subj_id

        # ── field_ordered ────────────────────────────────────────────────────
        elif atype == "field_ordered":
            prev_val: Optional[float] = None
            prev_id: str = ""
            for subj_id in (assertion.get("subjects") or []):
                subj_node = nodes.get(subj_id)
                if subj_node is None:
                    continue
                raw = _traverse_field(subj_node.header, assertion.get("field", ""))
                try:
                    val = float(raw)
                except (TypeError, ValueError):
                    continue
                if prev_val is not None and val <= prev_val:
                    issues.append(Issue(
                        node_id=subj_id, pass_num=32, field=field, severity="block",
                        reason=(
                            f"[{aid}] field '{assertion.get('field')}' is not strictly "
                            f"ascending: {prev_id}={prev_val} >= {subj_id}={val}"
                        ),
                    ))
                prev_val = val
                prev_id  = subj_id

        # ── outcome_exists ───────────────────────────────────────────────────
        elif atype == "outcome_exists":
            subj_id = assertion.get("subject", "")
            outcome = assertion.get("outcome", "")
            subj_node = nodes.get(subj_id)
            if subj_node is not None:
                wc_ids, obj_outcomes = _get_outcome_ids(subj_node.header)
                if outcome not in wc_ids and outcome not in obj_outcomes:
                    issues.append(Issue(
                        node_id=subj_id, pass_num=32, field=field, severity="block",
                        reason=(
                            f"[{aid}] {subj_id} does not declare outcome '{outcome}' "
                            f"in world_change[] or outcomes{{}}"
                        ),
                    ))

        # ── outcome_absent ───────────────────────────────────────────────────
        elif atype == "outcome_absent":
            subj_id = assertion.get("subject", "")
            outcome = assertion.get("outcome", "")
            subj_node = nodes.get(subj_id)
            if subj_node is not None:
                wc_ids, obj_outcomes = _get_outcome_ids(subj_node.header)
                if outcome in wc_ids or outcome in obj_outcomes:
                    issues.append(Issue(
                        node_id=subj_id, pass_num=32, field=field, severity="block",
                        reason=(
                            f"[{aid}] {subj_id} declares outcome '{outcome}' "
                            f"but this outcome must be absent"
                        ),
                    ))

        # ── mutual_exclusion ─────────────────────────────────────────────────
        elif atype == "mutual_exclusion":
            node_set = set(assertion.get("nodes") or [])
            if len(node_set) < 2:
                continue
            for story_id, story_node in stories.items():
                story_scenes = set(_get_story_scenes(story_node.header))
                if node_set.issubset(story_scenes):
                    listed = list(assertion.get("nodes", []))
                    issues.append(Issue(
                        node_id=story_id, pass_num=32, field=field, severity="block",
                        reason=(
                            f"[{aid}] story contains all of {listed} — "
                            f"these scenes are mutually exclusive and must not "
                            f"appear together in a single story"
                        ),
                    ))

        # ── complete_cluster ─────────────────────────────────────────────────
        elif atype == "complete_cluster":
            subjects = assertion.get("subjects") or []
            subject_set = set(subjects)
            via_field   = assertion.get("via", "")
            for subj_id in subjects:
                subj_node = nodes.get(subj_id)
                if subj_node is None:
                    continue
                via_value = _traverse_field(subj_node.header, via_field) or []
                if not isinstance(via_value, list):
                    via_value = [via_value]
                missing = subject_set - {subj_id} - set(via_value)
                if missing:
                    issues.append(Issue(
                        node_id=subj_id, pass_num=32, field=field, severity="block",
                        reason=(
                            f"[{aid}] {subj_id}.{via_field} does not include all "
                            f"cluster members; missing: {sorted(missing)}"
                        ),
                    ))

    return issues


# ─── Validation runner ────────────────────────────────────────────────────────

def _result_from_issues(issues: list[Issue], skip: bool = False) -> str:
    if skip:
        return "skip"
    if any(i.severity == "block" for i in issues):
        return "fail"
    if any(i.severity in ("warn", "inform") for i in issues):
        return "warn"
    return "pass"


def _stub_tainted_story_ids(nodes: dict[str, NodeFile]) -> set[str]:
    """Story IDs whose scenes[] directly references a stub scene.

    These stories are deferred from Pass 3 semantic checks (their scene
    chain is not yet fully authored) — but the rest of the universe is
    still validated. This is per-story deferral, not a universe-wide skip.
    """
    tainted: set[str] = set()
    for node in nodes.values():
        if node.node_type != "story":
            continue
        for ref in _get_story_scenes(node.header):
            target = nodes.get(ref)
            if target and target.header.get("status") == "stub":
                tainted.add(node.node_id)
                break
    return tainted


def validate_universe(
    nodes: dict[str, NodeFile],
    as_of: Optional[str] = None,
) -> dict:
    """Run all passes and return a result dict."""
    if as_of:
        nodes = apply_milestone_filter(nodes, as_of)

    # Resolve genre profile from the universe node
    genre = ""
    genre_overrides: dict = {}
    genre_rule_ids: set = set()
    coherence_model: str = ""
    for node in nodes.values():
        if node.node_type == "universe":
            genre = node.header.get("genre", "")
            if genre:
                profile = _get_genre_profile(genre)
                genre_overrides  = profile.get("check_overrides") or {}
                genre_rule_ids   = set(profile.get("genre_rules") or [])
                coherence_model  = profile.get("coherence_model", "")
            break

    p1 = run_pass1(nodes)
    p1_result = _result_from_issues(p1)

    skip_p2 = p1_result == "fail"
    p2 = [] if skip_p2 else run_pass2(nodes, p1)
    p2_result = _result_from_issues(p2, skip=skip_p2)

    # Pass 3 runs whenever Pass 2 did not fail. Stories whose scenes[] still
    # reference unauthored stub scenes are deferred per-story inside run_pass3
    # (not a universe-wide skip — clean stories are still validated).
    skip_p3 = p2_result in ("fail", "skip")
    p3 = [] if skip_p3 else run_pass3(
        nodes,
        genre_overrides=genre_overrides,
        genre_rule_ids=genre_rule_ids,
        coherence_model=coherence_model,
    )
    p3_result = _result_from_issues(p3, skip=skip_p3)

    # Pass 3L2 runs independently of Pass 3 — only needs Pass 2 to have passed
    skip_p3l2 = p2_result in ("fail", "skip")
    p3l2 = [] if skip_p3l2 else run_pass_3l2(nodes)
    p3l2_result = _result_from_issues(p3l2, skip=skip_p3l2)

    all_issues = p1 + p2 + p3 + p3l2
    failures = [i for i in all_issues if i.severity == "block"]
    warnings = [i for i in all_issues if i.severity in ("warn", "inform")]

    return {
        "pass_1_result":   p1_result,
        "pass_2_result":   p2_result,
        "pass_3_result":   p3_result,
        "pass_3l2_result": p3l2_result,
        "genre":           genre,
        "failures":        failures,
        "warnings":        warnings,
        "all_issues":      all_issues,
    }


# ─── Pretty-print output ──────────────────────────────────────────────────────

_SEVERITY_LABEL = {
    "block":  "[BLOCK]",
    "warn":   " [WARN]",
    "inform": " [INFO]",
}

_RESULT_COLOUR = {
    "pass": "\033[32mPASS\033[0m",
    "warn": "\033[33mWARN\033[0m",
    "fail": "\033[31mFAIL\033[0m",
    "skip": "\033[90mSKIP\033[0m",
}


def _print_result(result: dict, name: str = "") -> None:
    if name:
        print(f"\n{'='*60}")
        print(f"  Universe: {name}")
        genre = result.get("genre")
        if genre:
            print(f"  Genre:         {genre}")
        print(f"{'='*60}")

    passes = [
        (1,  "Schema Conformance",             "pass_1_result"),
        (2,  "Reference Resolution",           "pass_2_result"),
        (3,  "Semantic Graph",                 "pass_3_result"),
        (32, "Universe Fixture Assertions","pass_3l2_result"),
    ]
    for pass_num, pass_label, result_key in passes:
        pass_result = result.get(result_key, "pass")
        pass_issues = [i for i in result["all_issues"] if i.pass_num == pass_num]

        label_str = f"3L2" if pass_num == 32 else str(pass_num)
        print(f"\n--- Pass {label_str}: {pass_label} ---")
        for issue in pass_issues:
            label = _SEVERITY_LABEL.get(issue.severity, f"[{issue.severity.upper()}]")
            print(f"  {label}  {issue.node_id}  [{issue.field}]")
            print(f"           {issue.reason}")
        colour = _RESULT_COLOUR.get(pass_result, pass_result.upper())
        print(f"Pass {label_str}: {colour}")

    all_results = [result.get(k, "pass") for _, _, k in passes]
    non_skip = [r for r in all_results if r != "skip"]
    overall = "fail" if "fail" in non_skip else \
              "warn" if "warn" in non_skip else "pass"
    colour = _RESULT_COLOUR.get(overall, overall.upper())
    print(f"\nOverall: {colour}")


# ─── Test mode ────────────────────────────────────────────────────────────────

def _issue_key(item: dict) -> tuple:
    return (item.get("node_id", ""), item.get("pass", 0),
            item.get("field", ""), item.get("severity", ""))


def _run_fixture(fixture_dir: Path) -> tuple[bool, list[str]]:
    """
    Run validation against a single fixture. Returns (passed, list_of_diff_messages).
    """
    expected_path = fixture_dir / "expected.yaml"
    if not expected_path.exists():
        return False, [f"  Missing expected.yaml in {fixture_dir.name}"]

    with expected_path.open(encoding="utf-8") as f:
        expected = yaml.safe_load(f)

    # Determine which nodes to load
    universe_path = expected.get("universe_path")
    tag_filter = expected.get("tag_filter")

    if universe_path:
        # Resolve the path relative to the fixture directory
        resolved = (fixture_dir / universe_path).resolve()
        if resolved.exists():
            nodes = load_nodes(resolved, tag_filter)
        else:
            # Fallback: scan all universes/ for matching tag
            nodes = load_nodes(UNIVERSES_DIR, tag_filter)
    else:
        # Inline fixtures: load .md files from the fixture directory itself
        nodes = load_nodes(fixture_dir)

    as_of = expected.get("as_of")
    actual = validate_universe(nodes, as_of=as_of)

    diffs: list[str] = []

    # Compare pass results
    for key in ("pass_1_result", "pass_2_result", "pass_3_result"):
        exp_val = str(expected.get(key, "")).strip()
        act_val = actual[key]
        if exp_val != act_val:
            diffs.append(f"  {key}: expected '{exp_val}', got '{act_val}'")

    # Compare Pass 3L2 only when the fixture declares it
    if "pass_3l2_result" in expected:
        exp_val = str(expected["pass_3l2_result"]).strip()
        act_val = actual.get("pass_3l2_result", "pass")
        if exp_val != act_val:
            diffs.append(f"  pass_3l2_result: expected '{exp_val}', got '{act_val}'")

    # Compare failures and warnings as multisets of (node_id, pass, field, severity)
    exp_failures = Counter(_issue_key(i) for i in (expected.get("failures") or []))
    exp_warnings = Counter(_issue_key(i) for i in (expected.get("warnings") or []))

    act_failures = Counter(
        (i.node_id, i.pass_num, i.field, i.severity) for i in actual["failures"]
    )
    act_warnings = Counter(
        (i.node_id, i.pass_num, i.field, i.severity) for i in actual["warnings"]
    )

    for key, count in exp_failures.items():
        if act_failures[key] < count:
            diffs.append(f"  Missing failure: {key}")
    for key, count in act_failures.items():
        if exp_failures[key] < count:
            diffs.append(f"  Unexpected failure: {key}")

    for key, count in exp_warnings.items():
        if act_warnings[key] < count:
            diffs.append(f"  Missing warning: {key}")
    for key, count in act_warnings.items():
        if exp_warnings[key] < count:
            diffs.append(f"  Unexpected warning: {key}")

    return (len(diffs) == 0), diffs


def run_test_mode() -> int:
    """Run all fixtures. Returns exit code (0=all pass, 1=some fail)."""
    fixtures = sorted(TEST_DIR.iterdir())
    fixtures = [f for f in fixtures if f.is_dir() and (f / "expected.yaml").exists()]

    passed = 0
    failed = 0

    print(f"Running {len(fixtures)} test fixtures...\n")
    for fixture_dir in fixtures:
        name = fixture_dir.name
        ok, diffs = _run_fixture(fixture_dir)
        if ok:
            print(f"  PASS  {name}")
            passed += 1
        else:
            print(f"  FAIL  {name}")
            for d in diffs:
                print(d)
            failed += 1

    print(f"\n{passed}/{passed + failed} fixtures passed.")
    if failed:
        print(f"{failed} fixture(s) failed.")
        return 1
    print("All fixtures passed.")
    return 0


# ─── CLI ──────────────────────────────────────────────────────────────────────

def main() -> int:
    parser = argparse.ArgumentParser(
        description="NSM Validator — Pass 1/2/3/3L2 for Story Complete universes",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument(
        "--universe", "-c",
        metavar="NAME",
        help="Validate a single universe by name (e.g. three-pigs)",
    )
    parser.add_argument(
        "--test", "-t",
        action="store_true",
        help="Run the regression fixture suite in nsm/test/",
    )
    parser.add_argument(
        "--as-of",
        metavar="MILESTONE",
        help="Validate universe state at a specific milestone (e.g. v1.0)",
    )
    args = parser.parse_args()

    if args.test:
        return run_test_mode()

    if args.universe:
        target = UNIVERSES_DIR / args.universe
        if not target.exists():
            print(f"Error: universe '{args.universe}' not found "
                  f"in {UNIVERSES_DIR}", file=sys.stderr)
            return 1
        nodes = load_nodes(target)
        result = validate_universe(nodes, as_of=args.as_of)
        _print_result(result, name=args.universe)
        return 0 if "fail" not in (
            result["pass_1_result"], result["pass_2_result"],
            result["pass_3_result"], result.get("pass_3l2_result", "pass"),
        ) else 1

    # No flags — validate all universes
    if not UNIVERSES_DIR.exists():
        print(f"Error: universes directory not found at {UNIVERSES_DIR}",
              file=sys.stderr)
        return 1

    overall_exit = 0
    for universe_dir in sorted(UNIVERSES_DIR.iterdir()):
        if not universe_dir.is_dir():
            continue
        nodes = load_nodes(universe_dir)
        if not nodes:
            continue
        result = validate_universe(nodes, as_of=args.as_of)
        _print_result(result, name=universe_dir.name)
        if "fail" in (result["pass_1_result"], result["pass_2_result"],
                      result["pass_3_result"], result.get("pass_3l2_result", "pass")):
            overall_exit = 1

    return overall_exit


if __name__ == "__main__":
    sys.exit(main())
