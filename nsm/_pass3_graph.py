#!/usr/bin/env python3
# Copyright (c) 2026 Marc Gardiner. All rights reserved.
# Proprietary and confidential. See LICENSE in the project root.
"""
Pass 3 — Graph integrity checks.

3.1  Circular follows_from chains
3.2  Unresolved contradictions
3.3  Typed precondition outcome satisfiability
3.4  Orphaned preconditions (source not reachable via story chain)
3.10 Cross-story coherence (continuous universes)
"""

import sys as _sys
from pathlib import Path as _Path
from typing import Optional

_HERE = _Path(__file__).resolve().parent
if str(_HERE) not in _sys.path:
    _sys.path.insert(0, str(_HERE))

from _node_io import Issue, NodeFile
from _common import (
    _get_connections,
    _get_preconditions,
    _get_story_scenes,
    _is_typed_precondition,
)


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
    """3.4. A typed precondition sourcing from a scene not in the story chain is unreachable."""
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


def _p3_check_decision_log_missing(
    stories: dict[str, NodeFile], issues: list[Issue]
) -> None:
    """3.11. Stories with scope-narrowing follows_from connections but no decision_log.

    A story that declares follows_from has explicitly narrowed its scope to
    only apply after a prior story has executed. When no decision_log entry
    exists, the rationale for that dependency is undocumented. Surface as
    inform — the dependency may be intentional and well-understood, but the
    design intent should be recorded for future maintainers.
    """
    for story_id, story_node in stories.items():
        conns = _get_connections(story_node.header)
        follows_from = [r for r in (conns.get("follows_from") or []) if r]
        if not follows_from:
            continue
        if story_node.header.get("decision_log"):
            continue
        issues.append(Issue(
            node_id=story_id, pass_num=3,
            field="decision_log", severity="inform",
            reason=(
                f"story has scope-narrowing follows_from connections "
                f"({', '.join(follows_from)}) but no decision_log entry; "
                f"record the rationale for this dependency in decision_log "
                f"to preserve design intent (scope-narrowing.undocumented)"
            ),
        ))


def _p3_check_spec_root_cause(
    nodes: dict[str, NodeFile], issues: list[Issue]
) -> None:
    """3.12. Reverse spec traversal from failing eval_results.

    When an eval_result node declares result: fail, traverse the failing
    scene's follows_from chain backward to surface the spec causal path.
    This connects a runtime failure to the spec nodes that led to it,
    enabling spec-level root cause analysis without manual graph traversal.
    """
    failed_evals = [
        n for n in nodes.values()
        if n.node_type == "eval_result" and n.header.get("result") == "fail"
    ]
    if not failed_evals:
        return

    def _trace_backwards(scene_id: str, depth: int = 0, max_depth: int = 5) -> list[str]:
        """Return the follows_from ancestor chain for a scene, oldest-first."""
        if depth >= max_depth or scene_id not in nodes:
            return [scene_id]
        scene_node = nodes[scene_id]
        conns = _get_connections(scene_node.header)
        predecessors = [r for r in (conns.get("follows_from") or [])
                        if r in nodes and nodes[r].node_type == "scene"]
        if not predecessors:
            return [scene_id]
        chain = _trace_backwards(predecessors[0], depth + 1, max_depth)
        chain.append(scene_id)
        return chain

    for eval_node in failed_evals:
        scene_id = eval_node.header.get("scene_id")
        if not scene_id or scene_id not in nodes:
            continue
        chain = _trace_backwards(scene_id)
        if len(chain) <= 1:
            continue
        chain_str = " <- ".join(reversed(chain))
        issues.append(Issue(
            node_id=eval_node.node_id, pass_num=3,
            field="scene_id", severity="inform",
            reason=(
                f"eval_result failed for {scene_id}; "
                f"spec root-cause chain: {chain_str} "
                f"(spec.root-cause)"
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
