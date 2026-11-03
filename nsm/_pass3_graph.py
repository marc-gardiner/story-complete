#!/usr/bin/env python3
# Copyright (c) 2026 Marc Gardiner. All rights reserved.
# SPDX-License-Identifier: LicenseRef-PolyForm-Internal-Use-1.0.0
# The engine is source-available for internal business use only.
# See LICENSE (engine) and docs/LICENSING.md (what each license covers).
"""
Pass 3 — Graph integrity checks.

3.1  Circular follows_from chains
3.2  Unresolved contradictions
3.3  Typed precondition outcome satisfiability
3.4  Orphaned preconditions (source not reachable via story chain)
3.10 Cross-story coherence (continuous universes)
3.13 Milestone forward coherence (typed preconditions satisfy within milestone boundary)
3.14 Milestone boundary report (per-milestone world-state summary)
3.15 QUS conflict-free candidate (world_change[].sets conflicts without contradicts edge)
I13  Condition satisfiability

Node-state checks (I14–I16, C3–C4) live in _pass3_node_state.py.
"""

from pathlib import Path as _Path
_HERE = _Path(__file__).resolve().parent

import sys as _sys
from pathlib import Path as _Path
from typing import Optional

_HERE = _Path(__file__).resolve().parent
if str(_HERE) not in _sys.path:
    _sys.path.insert(0, str(_HERE))

from ._canonical import CanonicalizationError, outcome_block_hash
from ._node_io import Issue, NodeFile
from ._graph import UniverseGraph, find_cycle_over
from ._participation import node_status, participates
from ._common import (
    _get_connections,
    _get_preconditions,
    _get_scene_types,
    _get_story_scenes,
    _is_typed_precondition,
    _milestone_le,
    _milestone_key,
    normalize_outcome_id,
)


def _p3_check_circular_follows_from(
    scenes: dict[str, NodeFile], issues: list[Issue]
) -> None:
    """3.1. Detect circular follows_from chains among the nodes given.

    BR-I2 forbids any scene *or story* transitively following from itself. The check
    is node-type agnostic: Pass 3 calls it once with the participating scenes and once
    with the participating stories. It was only ever called with scenes, so a story
    loop (A follows B follows A) validated clean. Edges only count between nodes of
    the set passed in, so a story never forms a loop by routing through a scene.

    Uses the shared iterative `find_cycle_over` (an explicit stack, not recursion) —
    the same fix BUG-27 already applied to `UniverseGraph.find_cycle` — instead of a
    private recursive DFS, which crashed the validator with `RecursionError` on a
    `follows_from` chain past Python's default recursion limit (BUG-C13).
    """
    ff_graph: dict[str, list[str]] = {
        nid: [r for r in _get_connections(n.header).get("follows_from") or [] if r in scenes]
        for nid, n in scenes.items()
    }

    remaining = set(scenes)
    while True:
        cycle = find_cycle_over(lambda n: ff_graph.get(n, []), remaining)
        if not cycle:
            break
        entry = cycle[0]
        path_str = " → ".join(cycle)
        issues.append(Issue(
            node_id=entry, pass_num=3,
            field="connections.follows_from[0]", severity="block",
            reason=f"circular follows_from chain detected: {path_str}",
        ))
        remaining -= set(cycle[:-1])


def _p3_check_unresolved_contradictions(
    scenes: dict[str, NodeFile], override_contradicts: Optional[str],
    issues: list[Issue]
) -> None:
    """3.2. Scenes with an unresolved contradicts connection are merge-blocked.

    Resolved means BOTH endpoints carry a non-empty `resolution_note` (BR-I5,
    BUG-A04). The value is tested, not the key: "", whitespace and null document
    no decision. A target that is not an active scene here (missing, stub, retired)
    is Pass 2's concern, so only the declaring side is checked in that case.
    """
    def _has_note(n: NodeFile) -> bool:
        return bool(str(n.header.get("resolution_note") or "").strip())

    for nid, node in scenes.items():
        contradicts = _get_connections(node.header).get("contradicts") or []
        for ref in contradicts:
            target = scenes.get(ref)
            resolved = _has_note(node) and (target is None or _has_note(target))
            if not resolved and override_contradicts:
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


def _undeclared_outcome(source_node: NodeFile, source_id: str,
                        outcome_id: object) -> Optional[str]:
    """Why `source_node` does not produce `outcome_id`, or None if it does (BR-I8).

    One statement of the per-source rule, read by every typed reference — a scene's
    precondition (BR-I8) and a story's entry condition (BR-I23). Two copies of a rule
    that must agree is how BUG-07/08 and BUG-32 happened.

    Routed by source node TYPE, not by whether world_change happens to be non-empty
    (BUG-C12): a SCENE source with an empty/absent world_change was falling into the
    object-shaped `outcomes{}` branch, where `obj_outcomes` is always empty for a scene —
    so no block was ever raised for a made-up outcome name against such a source. An
    object (or condition) declaring no `outcomes` accepts any name, as it always has.
    """
    source_h = source_node.header
    wanted = normalize_outcome_id(outcome_id)
    if source_node.node_type == "scene":
        wc = source_h.get("world_change") or []
        declared = [e.get("id") for e in wc if isinstance(e, dict)]
        if wanted in {normalize_outcome_id(d) for d in declared}:
            return None
        return (f"{source_id}.world_change[] does not contain an entry with id "
                f"\"{outcome_id}\"; declared outcomes are: {declared}")
    obj_outcomes = source_h.get("outcomes") or {}
    if obj_outcomes and wanted not in {normalize_outcome_id(k) for k in obj_outcomes}:
        return "that node does not declare it in outcomes or world_change"
    return None


def _p3_check_typed_precondition_outcomes(
graph: "UniverseGraph", scenes: dict[str, NodeFile],
    override_precond: Optional[str], issues: list[Issue]
) -> None:
    """3.3. Typed preconditions must reference an outcome the source declares."""
    if not override_precond:
        return
    for nid, node in scenes.items():
        for i, p in enumerate(_get_preconditions(node.header)):
            if not _is_typed_precondition(p):
                continue
            source_id  = p["source"]
            outcome_id = p["outcome"]
            source_node = graph.get(source_id)
            if source_node is None:
                continue  # BR-I1 blocks a source that is not a node (3.4)
            if not participates(source_node):
                continue  # a stub/draft/retired source cannot satisfy a typed precondition
            why = _undeclared_outcome(source_node, source_id, outcome_id)
            if why:
                issues.append(Issue(
                    node_id=nid, pass_num=3,
                    field=f"preconditions[{i}]", severity=override_precond,
                    reason=(
                        f"typed precondition references outcome \"{outcome_id}\" "
                        f"from {source_id}, but {why}"
                    ),
                ))


def _p3_check_story_entry_conditions(
    graph: "UniverseGraph", stories: dict[str, NodeFile],
    override_precond: Optional[str], issues: list[Issue]
) -> None:
    """BR-I23. A story's typed entry condition must resolve, as a scene precondition does.

    The schema calls `entry_conditions` "a scene precondition applied to the whole
    journey", and the corpus writes them in the typed `{ source, outcome }` form — but
    nothing read them, so a deleted source or a misspelled outcome validated clean
    (BUG-D05). Three ways to fail, in the order a reader would check them: the source
    is not a node; it does not participate (a stub produces no world state —
    `_participation`'s rule, as BUG-A11 applied it to conditions); it does not declare
    the outcome (`_undeclared_outcome`, BR-I8's own rule). A null or blank outcome is
    Pass 1's (BR-S24) and never reaches here.
    """
    if not override_precond:
        return
    for story_id, story_node in stories.items():
        for i, ec in enumerate(story_node.header.get("entry_conditions") or []):
            if not _is_typed_precondition(ec):
                continue
            source_id, outcome_id = ec["source"], ec["outcome"]
            source_node = graph.get(source_id) if isinstance(source_id, str) else None
            if source_node is None:
                why = f"{source_id!r} is not a node in this universe"
            elif not participates(source_node):
                why = (f"{source_id} is {node_status(source_node)} and produces no world "
                       f"state")
            else:
                why = _undeclared_outcome(source_node, source_id, outcome_id)
            if why:
                issues.append(Issue(
                    node_id=story_id, pass_num=3,
                    field=f"entry_conditions[{i}]", severity=override_precond,
                    reason=(
                        f"typed entry condition requires outcome \"{outcome_id}\" from "
                        f"{source_id}, but {why} — the story can never begin (BR-I23)"
                    ),
                ))


def _p3_check_orphaned_preconditions(
    graph: "UniverseGraph", stories: dict[str, NodeFile],
    override_precond: Optional[str], coherence_model: str, issues: list[Issue]
) -> None:
    """3.4. A typed precondition must source from a scene that has already executed.

    Two paths reach a scene and both resolve (BR-I1):

      * earlier in the consuming story's `scenes[]` — order matters here
      * any scene of a transitively upstream story — the whole story has run

    Position is deliberately unchecked across a boundary. There is no global scene
    ordering in the graph, so comparing a scene in one story against a scene in
    another would assert a sequence the author never declared.

    Episodic universes keep the same-story rule: when stories are self-contained by
    design, depending on another story's outcome is the defect this check is for.
    An unknown coherence_model reads as continuous — inline fixtures carry no
    universe node, and only `episodic` narrows the rule.
    """
    episodic = coherence_model == "episodic"

    # Which stories carry a given scene — the `contains` edge, reversed. Used only to
    # explain a failure, so it is built once for the whole check rather than per story.
    scene_homes = graph.index_by_target("contains")

    for story_id, story_node in stories.items():
        story_scene_ids = _get_story_scenes(story_node.header)
        upstream_scenes: set = set()
        if not episodic:
            # `follows_from` is stored as its inverse, so a story's predecessors are the
            # sources of `leads_to` edges into it, and "transitively upstream" is the
            # ancestor set. Scoped to stories: A precedes B only if the graph says so
            # story-to-story, never by routing through a scene both happen to touch.
            for up_story in graph.ancestors(story_id, "leads_to", within=stories):
                upstream_scenes.update(_get_story_scenes(stories[up_story].header))

        for i, scene_id in enumerate(story_scene_ids):
            scene_node = graph.get(scene_id)
            if not participates(scene_node):
                continue
            for j, p in enumerate(_get_preconditions(scene_node.header)):
                if not _is_typed_precondition(p):
                    continue
                source_id = p["source"]
                if not source_id.startswith("scene."):
                    continue
                if not override_precond:
                    continue
                if source_id in story_scene_ids[:i] or source_id in upstream_scenes:
                    continue

                homes = [h for h in scene_homes.get(source_id, []) if h != story_id]
                if homes and not episodic:
                    # The scene exists in a story that is simply not declared upstream.
                    # Name the edge — a bare "unreachable" is what sends authors to prose.
                    where = ", ".join(sorted(homes))
                    reason = (
                        f"precondition source '{source_id}' is not reachable from "
                        f"{story_id}; {source_id} is in {where}, which is not upstream "
                        f"of {story_id} via follows_from — declare the dependency on "
                        f"{story_id}.connections.follows_from, or move the scene into "
                        f"{story_id}.scenes[]"
                    )
                else:
                    reason = (
                        f"precondition source '{source_id}' is not reachable "
                        f"via {story_id} scene chain prior to {scene_id}; "
                        f"{source_id} is not in {story_id}.scenes[]"
                    )
                    if episodic and homes:
                        reason += (
                            " — this universe's genre is episodic, so stories may "
                            "not depend on each other's outcomes"
                        )
                issues.append(Issue(
                    node_id=scene_id, pass_num=3,
                    field=f"preconditions[{j}]", severity=override_precond,
                    reason=reason,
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


def _p3_check_stale_eval(
graph: "UniverseGraph", issues: list[Issue]) -> None:
    """3.13. A stale eval_result is conformance unknown, never passing (BR-CT6).

    Every eval_result records the scene's outcome-block hash at run time. When the
    scene's current hash no longer matches, the conformance claim predates the spec it
    claims to be about: someone edited `expected_outcomes`, `world_change` or
    `pass_threshold` after the evidence was gathered.

    This is what closes the loop deterministically — editing a spec invalidates its own
    conformance claim with no process discipline required. Proof, in this system, knows
    when it has expired.

    **Warn, not block, and the distinction is the point.** A stale claim is not a false
    one: the spec moved and the evidence has not caught up, which is answered by
    re-running the suite rather than by correcting a defect. What must never happen is
    the scene being reported as *passing* on the strength of evidence about a different
    version of it — and the report reads this warning as "conformance unknown".

    Scope of the hash is fixed permanently (ADR 0006; meta.schema.yaml §
    ratification_semantics.outcome_block_canonicalization).
    """
    for nid in sorted(graph):
        node = graph[nid]
        if node.node_type != "eval_result":
            continue
        recorded = node.header.get("outcome_block_sha")
        if not recorded:
            # Pass 1 already blocks on the missing required field; saying so twice
            # would be two findings for one defect.
            continue
        scene_id = node.header.get("scene_id")
        scene = graph.get(scene_id) if scene_id else None
        if scene is None or scene.node_type != "scene":
            # Pass 2 reports the broken reference. An eval_result pointing at no scene
            # has no outcome block to compare against, and inventing a staleness finding
            # on top would bury the reference error that actually needs fixing.
            continue
        try:
            current = outcome_block_hash(scene.path.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError, CanonicalizationError):
            continue
        if current != recorded:
            issues.append(Issue(
                node_id=nid, pass_num=3, field="outcome_block_sha", severity="warn",
                reason=(
                    f"outcome_block_sha no longer matches {scene_id}'s current outcome "
                    f"block — conformance unknown, not passing (BR-CT6)"
                ),
                rule_id="continuity.stale-eval-result",
            ))


def _p3_check_spec_root_cause(
graph: "UniverseGraph", issues: list[Issue]
) -> None:
    """3.12. Reverse spec traversal from failing eval_results.

    When an eval_result node declares result: fail, traverse the failing
    scene's follows_from chain backward to surface the spec causal path.
    This connects a runtime failure to the spec nodes that led to it,
    enabling spec-level root cause analysis without manual graph traversal.
    """
    failed_evals = [
        n for n in graph.values()
        if n.node_type == "eval_result" and n.header.get("result") == "fail"
    ]
    if not failed_evals:
        return

    def _trace_backwards(scene_id: str, depth: int = 0, max_depth: int = 5) -> list[str]:
        """Return the follows_from ancestor chain for a scene, oldest-first."""
        if depth >= max_depth or scene_id not in graph:
            return [scene_id]
        scene_node = graph[scene_id]
        conns = _get_connections(scene_node.header)
        predecessors = [r for r in (conns.get("follows_from") or [])
                        if r in graph and graph[r].node_type == "scene"]
        if not predecessors:
            return [scene_id]
        chain = _trace_backwards(predecessors[0], depth + 1, max_depth)
        chain.append(scene_id)
        return chain

    for eval_node in failed_evals:
        scene_id = eval_node.header.get("scene_id")
        if not scene_id or scene_id not in graph:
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
    graph: "UniverseGraph", stories: dict[str, NodeFile],
    coherence_model: str, issues: list[Issue]
) -> None:
    """3.10. Cross-story coherence (continuous universes only)."""
    if coherence_model == "continuous" and len(stories) >= 2:
        all_active_scenes = graph.participating_of_type("scene")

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
        for story_id, story_node in stories.items():
            entry_conditions = story_node.header.get("entry_conditions") or []
            has_sourced = any(
                isinstance(ec, dict) and "source" in ec
                for ec in entry_conditions
            )
            if not has_sourced:
                continue
            if not [s for s in graph.sources(story_id, "leads_to") if s in stories]:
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


def _p3_check_milestone_forward_coherence(
graph: "UniverseGraph", scenes: dict[str, NodeFile],
    issues: list[Issue]
) -> None:
    """3.13. Milestone forward coherence.

    For each active scene with a milestone M, every typed precondition must
    source from a scene whose milestone is ≤ M (or is evergreen/unmilestoned).
    A source with milestone > M cannot have shipped when M delivers, so the
    precondition is unsatisfiable at the M boundary — this scene is effectively
    orphaned at its own milestone.

    Severity: warn.  Does not block merge; surfaces planning gaps.
    """
    for scene_id, scene_node in scenes.items():
        scene_milestone = scene_node.header.get("milestone")
        if not scene_milestone:
            continue
        scene_ms = str(scene_milestone)
        for i, p in enumerate(_get_preconditions(scene_node.header)):
            if not _is_typed_precondition(p):
                continue
            source_id = p["source"]
            source_node = graph.get(source_id)
            if source_node is None:
                continue  # Pass 2 handles missing refs
            source_milestone = source_node.header.get("milestone")
            if not source_milestone:
                continue  # evergreen source — always available
            source_ms = str(source_milestone)
            if not _milestone_le(source_ms, scene_ms):
                issues.append(Issue(
                    node_id=scene_id, pass_num=3,
                    field=f"preconditions[{i}]", severity="warn",
                    reason=(
                        f"{scene_id} (milestone {scene_ms}) has typed precondition "
                        f"sourcing from {source_id} (milestone {source_ms}); "
                        f"the source ships after the consumer — this precondition "
                        f"cannot be satisfied when {scene_ms} delivers "
                        f"(milestone.forward-coherence)"
                    ),
                ))


def _p3_check_milestone_boundary_report(
graph: "UniverseGraph", scenes: dict[str, NodeFile],
    issues: list[Issue]
) -> None:
    """3.14. Milestone boundary report.

    When a universe has 2+ distinct milestones, emits one INFORM per milestone
    on the universe node summarising: scene count, world changes produced by
    scenes in milestones ≤ M, typed preconditions required by scenes in M, and
    whether all those preconditions are satisfiable within milestones ≤ M.

    Only fires when a universe node exists and 2+ distinct milestones are present.
    The coherence status mirrors the forward-coherence check — if the report says
    "unsatisfied" for a milestone, a forward-coherence warn will also be present.
    """
    universe_node_id = next(
        (nid for nid, n in graph.items() if n.node_type == "universe"),
        None,
    )
    if universe_node_id is None:
        return

    # Keyed by the ordering key, not the spelling: `v1` and `v1.0` are one milestone and
    # must not be reported as two (BUG-A08). The first spelling seen names it.
    milestones: dict[tuple, str] = {}
    for scene_node in scenes.values():
        m = scene_node.header.get("milestone")
        if m and str(m).strip():
            milestones.setdefault(_milestone_key(str(m)), str(m))

    if len(milestones) < 2:
        return

    sorted_milestones = [milestones[k] for k in sorted(milestones)]

    for m in sorted_milestones:
        milestone_scenes = {
            nid: n for nid, n in scenes.items()
            if str(n.header.get("milestone") or "").strip()
            and _milestone_key(str(n.header["milestone"])) == _milestone_key(m)
        }

        # World-change IDs available from all scenes with milestone ≤ m
        produced: list[str] = []
        for scene_id, scene_node in scenes.items():
            # A blank milestone is evergreen, and _milestone_le says so (BUG-A15) — the
            # old `sm is None` gate sent "" through the comparator, which ranked it
            # after every numeric milestone and dropped its world changes from all of them.
            sm = scene_node.header.get("milestone")
            if _milestone_le(str(sm or ""), m):
                for wc in (scene_node.header.get("world_change") or []):
                    if isinstance(wc, dict) and wc.get("id"):
                        produced.append(f"{scene_id}.{wc['id']}")

        # Typed preconditions required by scenes in this milestone
        required: list[str] = []
        unsatisfied: list[str] = []
        for scene_id, scene_node in milestone_scenes.items():
            for p in _get_preconditions(scene_node.header):
                if not _is_typed_precondition(p):
                    continue
                source_id = p["source"]
                outcome = p["outcome"]
                source_node = graph.get(source_id)
                if source_node is None:
                    continue
                req_str = f"{source_id}.{outcome}"
                required.append(req_str)
                source_ms = source_node.header.get("milestone")
                if source_ms and not _milestone_le(str(source_ms), m):
                    unsatisfied.append(req_str)

        scene_count = len(milestone_scenes)
        produced_count = len(produced)
        if unsatisfied:
            coherence_note = f"{len(unsatisfied)} unsatisfied: {', '.join(unsatisfied)}"
        else:
            coherence_note = "all preconditions satisfiable"
        required_str = ", ".join(required) if required else "(none)"

        issues.append(Issue(
            node_id=universe_node_id, pass_num=3,
            field=f"milestone.{m}",
            severity="inform",
            reason=(
                f"milestone {m}: {scene_count} scene(s); "
                f"world changes available from ≤{m}: {produced_count}; "
                f"typed preconditions required: {required_str}; "
                f"coherence: {coherence_note} (milestone.boundary-report)"
            ),
        ))


def _p3_check_qus_conflict_free_candidate(
    scenes: dict[str, NodeFile], issues: list[Issue]
) -> None:
    """3.15. QUS conflict-free candidate detection.

    When two scenes each declare world_change[].sets entries with the same
    world-state key but conflicting values, they represent an implicit
    contradiction. If no contradicts edge exists between them, the conflict
    is untracked and may cause world-state ambiguity.

    The sets field is a dict: {"world-state-key": "value"}. Multiple keys may
    appear in one sets entry. A scene may declare sets on multiple world_change
    entries.

    Fires only when world_change[].sets is used. Silent on universes that do not
    use the sets field.

    Severity: warn.
    """
    # Build: {key: [(scene_id, value), ...]}
    key_assignments: dict[str, list[tuple[str, str]]] = {}
    for scene_id, scene_node in scenes.items():
        for wc_entry in (scene_node.header.get("world_change") or []):
            if not isinstance(wc_entry, dict):
                continue
            sets = wc_entry.get("sets")
            if not sets or not isinstance(sets, dict):
                continue
            for key, value in sets.items():
                key_assignments.setdefault(key, []).append((scene_id, str(value)))

    for key, assignments in key_assignments.items():
        # Group by value
        by_value: dict[str, list[str]] = {}
        for sid, val in assignments:
            by_value.setdefault(val, []).append(sid)

        if len(by_value) <= 1:
            continue  # all scenes agree on the value — no conflict

        # For each conflicting pair, check for a contradicts edge
        value_groups = list(by_value.items())
        reported: set[frozenset] = set()
        for i, (val_a, scenes_a) in enumerate(value_groups):
            for val_b, scenes_b in value_groups[i + 1:]:
                for scene_a in scenes_a:
                    for scene_b in scenes_b:
                        pair = frozenset((scene_a, scene_b))
                        if pair in reported:
                            continue
                        node_a = scenes.get(scene_a)
                        node_b = scenes.get(scene_b)
                        if not node_a or not node_b:
                            continue
                        contradicts_a = set(
                            _get_connections(node_a.header).get("contradicts") or []
                        )
                        contradicts_b = set(
                            _get_connections(node_b.header).get("contradicts") or []
                        )
                        if scene_b not in contradicts_a and scene_a not in contradicts_b:
                            reported.add(pair)
                            issues.append(Issue(
                                node_id=scene_a, pass_num=3,
                                field="world_change[].sets", severity="warn",
                                reason=(
                                    f"{scene_a} and {scene_b} both assign world-state "
                                    f"key '{key}' to conflicting values "
                                    f"('{val_a}' vs '{val_b}') without a contradicts "
                                    f"edge — add contradicts to make this conflict "
                                    f"explicit (qus.conflict-free-candidate)"
                                ),
                            ))


def _p3_check_world_change_on_typed_source(
graph: "UniverseGraph", scenes: dict[str, "NodeFile"], issues: list["Issue"]
) -> None:
    """BR-I9. Warn if a scene is a typed-precondition source but declares no world_change."""
    typed_sources: set[str] = set()
    for scene_node in scenes.values():
        for p in _get_preconditions(scene_node.header):
            if _is_typed_precondition(p):
                src = p["source"]
                if src.startswith("scene."):
                    typed_sources.add(src)
    for source_id in typed_sources:
        source_node = graph.get(source_id)
        if not participates(source_node):
            continue
        wc = source_node.header.get("world_change")
        if not wc:
            issues.append(Issue(
                node_id=source_id, pass_num=3, field="world_change", severity="warn",
                reason=(
                    f"{source_id} is referenced as a typed precondition source "
                    f"but declares no world_change array — it cannot produce any "
                    f"named outcome; add world_change entries or use a condition node "
                    f"as the source (BR-I9)"
                ),
            ))


def _p3_check_story_has_threshold_scene(
graph: "UniverseGraph", stories: dict[str, "NodeFile"], issues: list["Issue"]
) -> None:
    """BR-I10. Block if a story has no scene with scene_type threshold."""
    for story_id, story_node in stories.items():
        scene_ids = _get_story_scenes(story_node.header)
        has_threshold = False
        for sid in scene_ids:
            sn = graph.get(sid)
            if participates(sn):
                if "threshold" in _get_scene_types(sn.header):
                    has_threshold = True
                    break
        if not has_threshold:
            issues.append(Issue(
                node_id=story_id, pass_num=3,
                field="scenes[*].scene_type", severity="block",
                reason=(
                    f"{story_id} has no threshold scene — the precondition under "
                    f"which the story begins is unspecified; add a scene with "
                    f"scene_type: threshold (BR-I10)"
                ),
            ))


def _p3_check_story_has_resolution_scene(
graph: "UniverseGraph", stories: dict[str, "NodeFile"], issues: list["Issue"]
) -> None:
    """BR-I11. Block if a story has no scene with scene_type resolution."""
    for story_id, story_node in stories.items():
        scene_ids = _get_story_scenes(story_node.header)
        has_resolution = False
        for sid in scene_ids:
            sn = graph.get(sid)
            if participates(sn):
                if "resolution" in _get_scene_types(sn.header):
                    has_resolution = True
                    break
        if not has_resolution:
            issues.append(Issue(
                node_id=story_id, pass_num=3,
                field="scenes[*].scene_type", severity="block",
                reason=(
                    f"{story_id} has no resolution scene — the completion condition "
                    f"is unspecified; add a scene with scene_type: resolution (BR-I11)"
                ),
            ))


def _p3_check_interlude_at_boundaries(
graph: "UniverseGraph", stories: dict[str, "NodeFile"], issues: list["Issue"]
) -> None:
    """BR-I12. Warn if an interlude scene appears in a non-boundary position."""
    for story_node in stories.values():
        scene_ids = _get_story_scenes(story_node.header)
        total = len(scene_ids)
        for i, sid in enumerate(scene_ids):
            if i == 0 or i == total - 1:
                continue
            sn = graph.get(sid)
            if participates(sn):
                if "interlude" in _get_scene_types(sn.header):
                    issues.append(Issue(
                        node_id=sid, pass_num=3, field="scene_type", severity="warn",
                        reason=(
                            f"{sid} has scene_type interlude at a non-peripheral "
                            f"position in the story (index {i} of {total}) — "
                            f"interludes should appear at the edges of the story arc, "
                            f"not embedded mid-sequence (BR-I12)"
                        ),
                    ))


def _p3_check_condition_satisfiability(
    graph: "UniverseGraph", conditions: dict[str, "NodeFile"], issues: list["Issue"]
) -> None:
    """BR-I13. Block if no *participating* scene satisfies a condition.

    Naming scenes is not enough: a stub, draft or deprecated scene produces no world
    state, so `satisfied_by: ["scene.stub"]` makes the condition exactly as unreachable
    as `satisfied_by: []`. `_participation` states the rule — a non-participating node
    does not *satisfy* a check for anything still live — and this check applied only the
    other half of it (BUG-A11).
    """
    for cond_id, cond_node in conditions.items():
        satisfied_by = cond_node.header.get("satisfied_by") or []
        if not satisfied_by:
            issues.append(Issue(
                node_id=cond_id, pass_num=3, field="satisfied_by", severity="block",
                reason=(
                    f"{cond_id} declares satisfied_by: [] — no scene produces this "
                    f"world state; the condition is permanently unreachable (BR-I13)"
                ),
            ))
            continue
        if any(participates(graph.get(ref)) for ref in satisfied_by):
            continue
        named = ", ".join(
            f"{ref} is {node_status(graph.get(ref))}" if graph.get(ref) is not None
            else f"{ref} does not exist"
            for ref in satisfied_by
        )
        issues.append(Issue(
            node_id=cond_id, pass_num=3, field="satisfied_by", severity="block",
            reason=(
                f"{cond_id} has no participating scene in satisfied_by — {named}; no "
                f"live scene produces this world state, so the condition is "
                f"permanently unreachable (BR-I13)"
            ),
        ))
