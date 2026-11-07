#!/usr/bin/env python3
# Copyright (c) 2026 Marc Gardiner. All rights reserved.
# SPDX-License-Identifier: LicenseRef-PolyForm-Internal-Use-1.0.0
# The engine is source-available for internal business use only.
# See LICENSE (engine) and docs/LICENSING.md (what each license covers).
"""
Pass 3 — SPIDR decomposition gate check (3.9).

Gate is triggered when story.story_type is declared.
SPIDR is Mike Cohn's: Spike, Paths, Interfaces, Data, Rules. Detects P (paths),
I (interfaces), D (data) and R (rules) from the graph; S (spike) is Pass 4 only.
1 dimension → inform; 2 → warn; 3+ → block.
"""

from ._node_io import Issue, NodeFile
from ._graph import UniverseGraph
from ._participation import participates
from ._common import _get_preconditions, _get_rules_in_effect, _get_story_scenes
from ._common import _get_depends_on, gate_severity


def _p3_check_spidr(
graph: "UniverseGraph", stories: dict[str, NodeFile],
    issues: list[Issue]
) -> None:
    """3.9. SPIDR checks (gate: story.story_type must be declared)."""
    for story_id, story_node in stories.items():
        if not story_node.header.get("story_type"):
            continue  # SPIDR only runs when story_type is declared
        story_scene_ids = _get_story_scenes(story_node.header)
        if not story_scene_ids:
            continue

        story_dims: list[str] = []

        for scene_id in story_scene_ids:
            scene_node = graph.get(scene_id)
            if not participates(scene_node):
                continue
            sh = scene_node.header

            # P: the scene is a fork inside this story — it leads to two or more
            # participating scenes the story itself carries, so the user can go more
            # than one way within it. A branch that belongs to another story is
            # already split off and does not count. graph.targets reads leads_to
            # from both ends of the edge, as the branching check does (BUG-C15).
            paths = [t for t in graph.targets(scene_id, "leads_to")
                     if t in story_scene_ids and participates(graph.get(t))]
            if len(paths) >= 2:
                if "P" not in story_dims:
                    story_dims.append("P")
                issues.append(Issue(
                    node_id=scene_id, pass_num=3,
                    rule_id="spidr.p-multiple-paths",
                    field="connections.leads_to",
                    severity=gate_severity("spidr.p-multiple-paths", "inform"),
                    reason=(
                        f"scene leads to {len(paths)} scenes in this story — P dimension "
                        f"triggered; each path the user can take is a candidate "
                        f"story of its own (SPIDR P dimension)"
                    ),
                ))

            # I: scene's object has depends_on
            obj_ref  = sh.get("object")
            obj_node = graph.get(obj_ref) if obj_ref else None
            if participates(obj_node):
                obj_deps = _get_depends_on(obj_node.header)
                if obj_deps:
                    if "I" not in story_dims:
                        story_dims.append("I")
                    issues.append(Issue(
                        node_id=scene_id, pass_num=3,
                        rule_id="spidr.i-interface-dependency",
                        field="object.connections.depends_on",
                        severity=gate_severity("spidr.i-interface-dependency", "inform"),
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
                    rule_id="spidr.d-many-preconditions",
                    field="preconditions",
                    severity=gate_severity("spidr.d-many-preconditions", "inform"),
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
                    rule_id="spidr.r-multi-rule",
                    field="connections.rules_in_effect",
                    severity=gate_severity("spidr.r-multi-rule", "inform"),
                    reason=(
                        f"scene references {len(scene_rules)} rules_in_effect — "
                        f"R dimension triggered; scenes with more than 2 active rules "
                        f"may be covering a rules/policy split scenario (SPIDR R dimension)"
                    ),
                ))

            # R: a rule with a measurable bound (escalation_threshold) is a rule a first
            # story can relax and a later one can enforce.
            for rule_ref in scene_rules:
                rule_node = graph.get(rule_ref)
                if (participates(rule_node)
                        and "escalation_threshold" in rule_node.header):
                    if "R" not in story_dims:
                        story_dims.append("R")
                    issues.append(Issue(
                        node_id=scene_id, pass_num=3,
                        rule_id="spidr.r-quantitative-rule",
                        field="connections.rules_in_effect",
                        severity=gate_severity("spidr.r-quantitative-rule", "inform"),
                        reason=(
                            f"scene references quantitative rule {rule_ref} "
                            f"(escalation_threshold declared) — R dimension "
                            f"triggered; a first story can relax the bound and a "
                            f"later one enforce it (SPIDR R dimension)"
                        ),
                    ))
                    break  # one inform per scene

        # Story-level aggregate
        dim_count  = len(story_dims)
        dim_labels = ", ".join(story_dims)

        if dim_count == 1:
            issues.append(Issue(
                node_id=story_id, pass_num=3, field="scenes",
                rule_id="spidr.story-1-dimension",
                severity=gate_severity("spidr.story-1-dimension", "inform"),
                reason=(
                    f"story triggers 1 SPIDR dimension ({dim_labels}) — "
                    f"splitting opportunity; no action required but splitting may "
                    f"improve delivery granularity (SPIDR 1-dimension inform)"
                ),
            ))
        elif dim_count == 2:
            issues.append(Issue(
                node_id=story_id, pass_num=3, field="scenes",
                rule_id="spidr.story-2-dimensions",
                severity=gate_severity("spidr.story-2-dimensions", "warn"),
                reason=(
                    f"story triggers 2 SPIDR dimensions ({dim_labels}) — "
                    f"soft split signal; consider splitting this story by dimension "
                    f"before merge (SPIDR 2-dimension warn)"
                ),
            ))
        elif dim_count >= 3:
            issues.append(Issue(
                node_id=story_id, pass_num=3, field="scenes",
                rule_id="spidr.story-3plus-dimensions",
                severity=gate_severity("spidr.story-3plus-dimensions", "block"),
                reason=(
                    f"story triggers {dim_count} SPIDR dimensions ({dim_labels}) — "
                    f"hard split block; story must be split by dimension before it "
                    f"can merge (SPIDR 3-dimension block)"
                ),
            ))
