#!/usr/bin/env python3
# Copyright (c) 2026 Marc Gardiner. All rights reserved.
# SPDX-License-Identifier: LicenseRef-PolyForm-Internal-Use-1.0.0
# The engine is source-available for internal business use only.
# See LICENSE (engine) and docs/LICENSING.md (what each license covers).
"""
Pass 3 — Node-state checks.

I14 Character state completeness (character_state without character_state_after)
I15 Emotional arc has character state (scenes in emotional-arc stories)
I16 Emotional vocabulary (character_state.emotional against canonical vocabulary)
C3  contrasts_with shared elements (minimum 2 of {character, location, object})
C4  runs_parallel_to / follows_from coexistence on the same pair
"""

import sys as _sys
from pathlib import Path as _Path

_HERE = _Path(__file__).resolve().parent
if str(_HERE) not in _sys.path:
    _sys.path.insert(0, str(_HERE))

from _node_io import Issue, NodeFile
from _common import (
    _get_connections,
    _get_story_scenes,
    _load_emotion_vocabulary,
)


def _p3_check_character_state_completeness(
    scenes: dict[str, "NodeFile"], issues: list["Issue"]
) -> None:
    """BR-I14. Warn if character_state is declared without character_state_after."""
    for scene_id, scene_node in scenes.items():
        h = scene_node.header
        if h.get("character_state") and "character_state_after" not in h:
            issues.append(Issue(
                node_id=scene_id, pass_num=3,
                field="character_state_after", severity="warn",
                reason=(
                    f"{scene_id} declares character_state but omits "
                    f"character_state_after — the character arc through this scene "
                    f"is incomplete; add character_state_after to declare how the "
                    f"character state changes (BR-I14)"
                ),
            ))


def _p3_check_emotional_arc_has_character_state(
    nodes: dict[str, "NodeFile"], stories: dict[str, "NodeFile"], issues: list["Issue"]
) -> None:
    """BR-I15. Warn if a story declares emotional_arc but a scene lacks character_state."""
    for story_id, story_node in stories.items():
        if not story_node.header.get("emotional_arc"):
            continue
        for sid in _get_story_scenes(story_node.header):
            sn = nodes.get(sid)
            if sn and sn.header.get("status") not in ("stub", "draft"):
                if not sn.header.get("character_state"):
                    issues.append(Issue(
                        node_id=sid, pass_num=3,
                        field="character_state", severity="warn",
                        reason=(
                            f"{sid} is part of {story_id} which declares an "
                            f"emotional_arc, but this scene lacks character_state — "
                            f"the emotional arc cannot be traced through this scene "
                            f"(BR-I15)"
                        ),
                    ))


def _p3_check_emotional_vocabulary(
    scenes: dict[str, "NodeFile"], issues: list["Issue"]
) -> None:
    """BR-I16. Warn if character_state.emotional is not in meta.emotion-vocabulary.yaml."""
    vocab = _load_emotion_vocabulary()
    if not vocab:
        return
    for scene_id, scene_node in scenes.items():
        h = scene_node.header
        for field_name in ("character_state", "character_state_after"):
            state = h.get(field_name)
            if not isinstance(state, dict):
                continue
            emotional = state.get("emotional")
            if emotional is None:
                continue
            norm = str(emotional).lower().strip()
            if norm not in vocab:
                issues.append(Issue(
                    node_id=scene_id, pass_num=3,
                    field=f"{field_name}.emotional", severity="warn",
                    reason=(
                        f"{scene_id}.{field_name}.emotional value '{emotional}' "
                        f"is not in meta.emotion-vocabulary.yaml — use a canonical "
                        f"term or add it to extended_terms (BR-I16)"
                    ),
                ))


def _p3_check_contrasts_with_shared_elements(
    scenes: dict[str, "NodeFile"], issues: list["Issue"]
) -> None:
    """BR-C3. Warn if a contrasts_with pair shares fewer than 2 of {character, location, object}."""
    reported: set = set()
    for scene_id, scene_node in scenes.items():
        for target_id in _get_connections(scene_node.header).get("contrasts_with", []):
            pair = frozenset({scene_id, target_id})
            if pair in reported:
                continue
            target_node = scenes.get(target_id)
            if target_node is None:
                continue
            ha, hb = scene_node.header, target_node.header
            shared = sum([
                bool(ha.get("primary_character") and
                     ha.get("primary_character") == hb.get("primary_character")),
                bool(ha.get("location") and
                     ha.get("location") == hb.get("location")),
                bool(ha.get("object") and
                     ha.get("object") == hb.get("object")),
            ])
            if shared < 2:
                reported.add(pair)
                issues.append(Issue(
                    node_id=scene_id, pass_num=3,
                    field="connections.contrasts_with", severity="warn",
                    reason=(
                        f"{scene_id} contrasts_with {target_id} but shares "
                        f"only {shared} of {{primary_character, location, object}} "
                        f"(minimum 2 required) — a contrast between nodes with "
                        f"little in common is not a meaningful contrast (BR-C3)"
                    ),
                ))


def _p3_check_parallel_follows_from_coexist(
    scenes: dict[str, "NodeFile"], issues: list["Issue"]
) -> None:
    """BR-C4. Warn if the same scene pair has both runs_parallel_to and follows_from."""
    for scene_id, scene_node in scenes.items():
        conns = _get_connections(scene_node.header)
        parallel = set(conns.get("runs_parallel_to", []) or [])
        follows  = set(conns.get("follows_from", []) or [])
        for target_id in parallel & follows:
            issues.append(Issue(
                node_id=scene_id, pass_num=3,
                field="connections.runs_parallel_to", severity="warn",
                reason=(
                    f"{scene_id} declares runs_parallel_to {target_id} and also "
                    f"follows_from {target_id} — these are semantically contradictory; "
                    f"a node cannot be both causally dependent on and simultaneous "
                    f"with the same node (BR-C4)"
                ),
            ))
