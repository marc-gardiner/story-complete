"""Frontier computation for the Story Complete universe serializer.

Computes the set of stub nodes whose immediate hard dependencies are satisfied,
identifying the next authoring boundary for CMS integration (--frontier flag).
"""
from __future__ import annotations

import sys
from pathlib import Path

_NSM_DIR = Path(__file__).resolve().parent.parent / "nsm"
if str(_NSM_DIR) not in sys.path:
    sys.path.insert(0, str(_NSM_DIR))
from _node_io import NodeFile  # type: ignore

_STUB_STATUSES = {"stub"}
_COMPLETE_STATUSES = {"draft", "active", "deprecated"}

_HARD_DEPS: dict[str, list[str]] = {
    # Direct reference fields that must resolve to non-stub nodes
    "scene":     ["primary_character", "location", "object"],
    "story":     ["character"],
    "object":    [],   # depends_on checked separately
    "rule":      [],
    "character": [],
    "location":  [],
    "condition": [],
}


def compute_frontier(nodes: dict[str, NodeFile]) -> list[str]:
    """Return IDs of stub nodes whose immediate hard dependencies are all non-stub.

    A node is on the frontier when all nodes it directly references are present
    and not stubs — meaning it is the next bounded authoring step.
    For objects: all depends_on must be non-stub.
    For scenes: primary_character, location, and object must be non-stub.
    For stories: character must be non-stub and at least one referenced scene is non-stub.
    """
    frontier: list[str] = []

    for nid, node in nodes.items():
        if node.header.get("status") not in _STUB_STATUSES:
            continue

        ntype = node.node_type
        deps_satisfied = True

        for field in _HARD_DEPS.get(ntype, []):
            ref = node.header.get(field)
            if not ref:
                continue
            dep = nodes.get(ref)
            if dep is None or dep.header.get("status") in _STUB_STATUSES:
                deps_satisfied = False
                break

        if not deps_satisfied:
            continue

        if ntype == "object":
            for dep_id in (node.header.get("depends_on") or []):
                dep = nodes.get(dep_id)
                if dep is None or dep.header.get("status") in _STUB_STATUSES:
                    deps_satisfied = False
                    break

        if not deps_satisfied:
            continue

        if ntype == "story":
            scene_ids = node.header.get("scenes") or []
            has_ready_scene = any(
                nodes.get(s) is not None
                and nodes[s].header.get("status") not in _STUB_STATUSES
                for s in scene_ids
                if isinstance(s, str)
            )
            if scene_ids and not has_ready_scene:
                continue

        frontier.append(nid)

    return sorted(frontier)
