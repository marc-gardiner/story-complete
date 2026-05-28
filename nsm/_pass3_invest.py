#!/usr/bin/env python3
# Copyright (c) 2026 Marc Gardiner. All rights reserved.
# Proprietary and confidential. See LICENSE in the project root.
"""
Pass 3 — INVEST gate check (3.8).

Gate is triggered when story.story_type is declared.
Checks: I (independence), V (value delivery), E (estimability/completeness),
S (size), T (testability).
"""

import sys as _sys
from pathlib import Path as _Path
from typing import Optional

_HERE = _Path(__file__).resolve().parent
if str(_HERE) not in _sys.path:
    _sys.path.insert(0, str(_HERE))

from _node_io import Issue, NodeFile
from _common import _get_connections, _get_scene_types, _get_story_scenes


def _p3_check_invest(
    nodes: dict[str, NodeFile], stories: dict[str, NodeFile],
    override_adversarial: Optional[str], issues: list[Issue],
    override_invest_i: Optional[str] = "warn",
    genre: str = "",
) -> None:
    """3.8. INVEST checks (gate: story.story_type must be declared)."""
    for story_id, story_node in stories.items():
        h = story_node.header
        story_type = h.get("story_type")
        if not story_type:
            continue  # INVEST only runs when story_type is declared

        story_scene_ids = _get_story_scenes(h)
        story_conns     = _get_connections(h)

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

        # INVEST I: non-empty follows_from — severity controlled by genre override
        if story_conns.get("follows_from") and override_invest_i:
            issues.append(Issue(
                node_id=story_id, pass_num=3,
                field="connections.follows_from", severity=override_invest_i,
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

        # INVEST E: world_effects absent or empty → warn (BR-IV4)
        we = h.get("world_effects")
        we_key_present = "world_effects" in h
        if we_key_present and not we:
            # Present-but-empty: always warn (original check)
            issues.append(Issue(
                node_id=story_id, pass_num=3,
                field="world_effects", severity="warn",
                reason=(
                    "story has no world_effects — definition of done is "
                    "unspecified (INVEST E criterion)"
                ),
            ))
        elif not we_key_present and genre:
            # Key entirely absent: warn only in full universes (genre-gated, BR-IV4)
            issues.append(Issue(
                node_id=story_id, pass_num=3,
                field="world_effects", severity="warn",
                reason=(
                    "story has no world_effects key — definition of done is "
                    "unspecified (INVEST E criterion, BR-IV4)"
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
