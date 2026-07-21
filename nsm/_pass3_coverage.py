#!/usr/bin/env python3
# Copyright (c) 2026 Marc Gardiner. All rights reserved.
# SPDX-License-Identifier: LicenseRef-PolyForm-Internal-Use-1.0.0
# The engine is source-available for internal business use only.
# See LICENSE (engine) and docs/LICENSING.md (what each license covers).
"""
Pass 3 — Coverage checks.

3.5  Object coverage (every top-level object must be exercised by a scene)
3.6  Character coverage (every character must appear in a story or scene)
3.7  Rule coverage (every rule must be referenced in at least one scene)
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
from ._common import _get_connections, _get_coverage_roles, _get_depends_on, _get_rules_in_effect


def _dependency_objects(objects: dict[str, "NodeFile"]) -> set:
    """Objects reachable via depends_on — support utilities, not top-level capabilities.

    Exempt from scene coverage (3.5) and from adversarial coverage (BR-I6). Both checks
    built this set independently and identically; one definition means they cannot drift
    into disagreeing about what counts as a dependency.
    """
    dependency: set = set()
    for obj_node in objects.values():
        dependency.update(_get_depends_on(obj_node.header))
    return dependency


def _p3_check_object_coverage(
    graph: "UniverseGraph", objects: dict[str, NodeFile],
    has_active_stories: bool, issues: list[Issue]
) -> None:
    """3.5. Every top-level object must be exercised by at least one scene."""
    # "exercised" is the `exercises` edge, from the participating scenes only — a
    # retired scene must not cover a live capability (BR-DP1, the silent direction).
    scenes = graph.participating_of_type("scene")
    objects_exercised = {
        t for nid in scenes for t in graph.targets(nid, "exercises")
    }
    # Dependency objects are support utilities, not top-level capabilities.
    dependency_objects = _dependency_objects(objects)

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
    """3.6. A character must appear in at least one story or scene."""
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
    """3.7. Every rule must be exercised by at least one scene's rules_in_effect."""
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


def _p3_check_object_adversarial_coverage(
    scenes: dict[str, "NodeFile"], objects: dict[str, "NodeFile"],
    issues: list["Issue"]
) -> None:
    """BR-I6. Warn if an object has no adversarial scene exercising it."""
    dependency_objects = _dependency_objects(objects)
    adversarial_objects: set[str] = set()
    for scene_node in scenes.values():
        if "adversarial" in _get_coverage_roles(scene_node.header):
            obj = scene_node.header.get("object")
            if obj:
                adversarial_objects.add(obj)
    for obj_id in objects:
        if obj_id in dependency_objects:
            continue
        if obj_id not in adversarial_objects:
            issues.append(Issue(
                node_id=obj_id, pass_num=3,
                field="connections.scenes", severity="warn",
                reason=(
                    f"{obj_id} has no adversarial scene — failure modes for this "
                    f"capability are untested; add a scene with coverage_role: adversarial "
                    f"that exercises {obj_id} (BR-I6)"
                ),
            ))
