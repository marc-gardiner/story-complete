#!/usr/bin/env python3
# Copyright (c) 2026 Marc Gardiner. All rights reserved.
# SPDX-License-Identifier: LicenseRef-PolyForm-Internal-Use-1.0.0
# The engine is source-available for internal business use only.
# See LICENSE (engine) and docs/LICENSING.md (what each license covers).
"""
Pass 3 — Narrative theory checks.

B1  greimas.undeclared-actant-role
B2  greimas.opponent-without-mitigation
B4  cov.signal-reaction-symmetry
B5  genette.focalization-violation
B6  branching.outcomes-required
"""

from pathlib import Path as _Path
_HERE = _Path(__file__).resolve().parent

import sys as _sys
from pathlib import Path as _Path
from typing import Optional

_HERE = _Path(__file__).resolve().parent
if str(_HERE) not in _sys.path:
    _sys.path.insert(0, str(_HERE))

from ._node_io import Issue, NodeFile
from ._graph import UniverseGraph
from ._participation import participates
from ._common import (
    _get_preconditions,
    _get_rules_in_effect,
    _get_story_scenes,
    _is_typed_precondition,
    _get_depends_on,
    normalize_outcome_id,
)


def _p3_check_greimas_undeclared_actant_role(
graph: "UniverseGraph", stories: dict[str, NodeFile],
    rules: dict[str, NodeFile], issues: list[Issue]
) -> None:
    """B1. Warn when a rule with actant_roles declared appears in a story's
    rules_in_effect but that story is absent from the actant_roles map."""
    warned: set[tuple[str, str]] = set()
    for story_id, story_node in stories.items():
        for scene_id in _get_story_scenes(story_node.header):
            scene_node = graph.get(scene_id)
            if not participates(scene_node):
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
graph: "UniverseGraph", stories: dict[str, NodeFile],
    issues: list[Issue]
) -> None:
    """B4. Every story with a signal outcome must have a paired explanation outcome."""
    for story_id, story_node in stories.items():
        signal_scenes: list[str] = []
        has_explanation = False
        for scene_id in _get_story_scenes(story_node.header):
            scene_node = graph.get(scene_id)
            if not participates(scene_node):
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
graph: "UniverseGraph", scenes: dict[str, NodeFile],
    issues: list[Issue]
) -> None:
    """B5. Scene preconditions must not reference object outcomes absent from exposes."""
    for scene_id, scene_node in scenes.items():
        for i, p in enumerate(_get_preconditions(scene_node.header)):
            if not _is_typed_precondition(p):
                continue
            source_id = p.get("source", "")
            if not source_id.startswith("object."):
                continue
            source_obj = graph.get(source_id)
            if source_obj is None:
                continue
            if not participates(source_obj):
                continue  # a stub/draft/retired source cannot hold anything accountable
            exposes = source_obj.header.get("exposes")
            if not exposes:
                continue  # opt-in: no exposes → check suppressed
            outcome = p.get("outcome", "")
            if normalize_outcome_id(outcome) not in {
                normalize_outcome_id(e) for e in exposes
            }:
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


def _p3_check_branching_outcomes_required(
graph: "UniverseGraph",
    scenes: dict[str, NodeFile],
    override: Optional[str],
    issues: list[Issue],
) -> None:
    """B6. branching.outcomes-required — every scene that is a decision fork
    (leads_to ≥2 targets) or references a rule with escalation_threshold must
    declare ≥2 outcomes in world_change[]."""
    if not override:
        return

    for scene_id, scene in scenes.items():
        # graph.targets computes leads_to from BOTH a scene's own connections.leads_to
        # AND the inverse of every other scene's connections.follows_from (BUG-C15):
        # reading the raw header field alone misses a fork declared purely by two
        # sibling scenes' follows_from pointing back at this one.
        leads_to = graph.targets(scene_id, "leads_to")
        rules_in_effect = _get_rules_in_effect(scene.header)
        world_change = scene.header.get("world_change") or []

        is_fork = len(leads_to) >= 2
        has_threshold_rule = any(
            graph[r].header.get("escalation_threshold") is not None
            for r in rules_in_effect if r in graph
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
