#!/usr/bin/env python3
# Copyright (c) 2026 Marc Gardiner. All rights reserved.
# Proprietary and confidential. See LICENSE in the project root.
"""
NSM Validator — Pass 3: Semantic graph.

run_pass3 partitions non-stub nodes by type and dispatches to a set of
independently testable check helpers (mirroring run_pass1 / run_pass2).
Each helper takes the shared node partitions plus resolved genre overrides
and the shared issues list, appending any Issue it finds. Helpers do not
short-circuit each other, preserving the original linear behaviour exactly.
"""

import sys as _sys
from pathlib import Path as _Path

_HERE = _Path(__file__).resolve().parent
if str(_HERE) not in _sys.path:
    _sys.path.insert(0, str(_HERE))

from typing import Optional

from _node_io import Issue, NodeFile
from _common import (
    _apply_genre_override,
    _get_connections,
    _get_depends_on,
    _get_preconditions,
    _get_rules_in_effect,
    _get_scene_types,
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
        # story_type may be a list; use the minimum spine position across all declared types
        types_list = story_type if isinstance(story_type, list) else [story_type]
        positions = [_PROPP_SPINE_POSITION[t] for t in types_list if t in _PROPP_SPINE_POSITION]
        if not positions:
            continue  # adversarial (suppressed) or accessibility (inherited)
        story_pos = min(positions)

        for pred_id in _get_connections(h).get("follows_from", []):
            pred_node = stories.get(pred_id)
            if pred_node is None:
                continue
            pred_type = pred_node.header.get("story_type")
            if not pred_type:
                continue
            pred_types_list = pred_type if isinstance(pred_type, list) else [pred_type]
            pred_positions = [_PROPP_SPINE_POSITION[t] for t in pred_types_list if t in _PROPP_SPINE_POSITION]
            if not pred_positions:
                continue
            pred_pos = min(pred_positions)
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


def _p3_check_branching_outcomes_required(
    nodes: dict[str, NodeFile],
    scenes: dict[str, NodeFile],
    override: Optional[str],
    issues: list[Issue],
) -> None:
    """B6. branching.outcomes-required — every scene that is a decision fork
    (leads_to ≥2 targets) or references a rule with escalation_threshold must
    declare ≥2 outcomes in world_change[]. Required in maintenance-service and
    other diagnostic genres where every action step can resolve multiple ways."""
    if not override:
        return

    for scene_id, scene in scenes.items():
        conns = _get_connections(scene.header)
        leads_to = conns.get("leads_to", [])
        rules_in_effect = _get_rules_in_effect(scene.header)
        world_change = scene.header.get("world_change") or []

        is_fork = len(leads_to) >= 2
        has_threshold_rule = any(
            nodes[r].header.get("escalation_threshold") is not None
            for r in rules_in_effect if r in nodes
        )

        if not (is_fork or has_threshold_rule):
            continue

        if len(world_change) < 2:
            trigger = (
                f"leads_to {len(leads_to)} targets" if is_fork
                else "references a rule with escalation_threshold"
            )
            issues.append(Issue(
                node_id=scene_id, pass_num=3,
                field="world_change",
                severity=override,
                reason=(
                    f"{scene_id} is a decision fork ({trigger}) but declares only "
                    f"{len(world_change)} world_change outcome(s) — every branch "
                    f"point must declare ≥2 outcomes in world_change[] "
                    f"(branching.outcomes-required)"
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


def run_pass3(
    nodes: dict[str, NodeFile],
    genre_overrides: Optional[dict] = None,
    genre_rule_ids: Optional[set] = None,
    coherence_model: str = "",
    genre: str = "",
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
    # B3b and B3c are opt-in per genre: default suppressed when key absent or
    # the universe has no genre. The presence of a genre — not a coherence_model
    # proxy — is the correct guard (a genre profile may legitimately omit
    # coherence_model while still wanting B3b/B3c enforced).
    _has_genre             = bool(genre)
    _propp_loc_raw         = _go.get("propp_location_check", "suppressed")
    _override_propp_loc    = _apply_genre_override("warn", _propp_loc_raw) if _has_genre else None
    _propp_acq_raw         = _go.get("propp_acquisition_check", "suppressed")
    _override_propp_acq    = _apply_genre_override("warn", _propp_acq_raw) if _has_genre else None
    _branching_raw         = _go.get("branching_outcomes_required", "suppressed")
    _override_branching    = _apply_genre_override("block", _branching_raw) if _has_genre else None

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
    _p3_check_branching_outcomes_required(nodes, scenes, _override_branching, issues)

    return issues
