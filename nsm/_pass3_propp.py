#!/usr/bin/env python3
# Copyright (c) 2026 Marc Gardiner. All rights reserved.
# SPDX-License-Identifier: LicenseRef-PolyForm-Internal-Use-1.0.0
# The engine is source-available for internal business use only.
# See LICENSE (engine) and docs/LICENSING.md (what each license covers).
"""
Pass 3 — Proppian narrative structure checks.

B3   propp.sequence-violation — predecessor has higher spine ordinal
B3b  propp.location-transition-violation — location arc moves backward
B3c  propp.acquisition-outcome-required — core-journey has no signal outcome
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
from ._common import _get_connections, _get_story_scenes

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
        types_list = story_type if isinstance(story_type, list) else [story_type]
        positions = [_PROPP_SPINE_POSITION[t] for t in types_list if t in _PROPP_SPINE_POSITION]
        if not positions:
            continue
        story_pos = min(positions)

        for pred_id in _get_connections(h).get("follows_from") or []:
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
graph: "UniverseGraph",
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
        scene_ids = _get_story_scenes(story_node.header)
        prev_ordinal: Optional[int] = None
        prev_loc_id: Optional[str] = None
        prev_func: Optional[str] = None

        for scene_id in scene_ids:
            scene_node = graph.get(scene_id)
            if scene_node is None or scene_node.node_type != "scene":
                continue

            loc_id = scene_node.header.get("location")
            if not loc_id:
                continue

            loc_node = graph.get(loc_id)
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
graph: "UniverseGraph",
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

        scene_ids = _get_story_scenes(story_node.header)
        has_signal = False

        for scene_id in scene_ids:
            scene_node = graph.get(scene_id)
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
