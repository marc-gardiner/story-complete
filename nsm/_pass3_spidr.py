#!/usr/bin/env python3
# Copyright (c) 2026 Marc Gardiner. All rights reserved.
# SPDX-License-Identifier: LicenseRef-PolyForm-Internal-Use-1.0.0
# The engine is source-available for internal business use only.
# See LICENSE (engine) and docs/LICENSING.md (what each license covers).
"""
Pass 3 — SPIDR decomposition gate check (3.9).

Gate is triggered when story.story_type is declared.
Detects P (performance), I (interface), D (data), R (rules) dimensions.
1 dimension → inform; 2 → warn; 3+ → block.
"""

import sys as _sys
from pathlib import Path as _Path

_HERE = _Path(__file__).resolve().parent
if str(_HERE) not in _sys.path:
    _sys.path.insert(0, str(_HERE))

from _node_io import Issue, NodeFile
from _common import _get_preconditions, _get_rules_in_effect, _get_story_scenes
from _common import _get_depends_on, gate_severity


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

        story_dims: list[str] = []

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
                        rule_id="spidr.p-quantitative-rule",
                        field="connections.rules_in_effect",
                        severity=gate_severity("spidr.p-quantitative-rule", "inform"),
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
