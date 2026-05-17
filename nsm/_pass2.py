#!/usr/bin/env python3
# Copyright (c) 2026 Marc Gardiner. All rights reserved.
# Proprietary and confidential. See LICENSE in the project root.
"""
NSM Validator — Pass 2: Reference resolution.

run_pass2 verifies that every node reference resolves to a node that exists
in the universe, applying the stub-target policy for scenes[] and foreshadows.
"""

import sys as _sys
from pathlib import Path as _Path

_HERE = _Path(__file__).resolve().parent
if str(_HERE) not in _sys.path:
    _sys.path.insert(0, str(_HERE))

from _node_io import Issue, NodeFile
from _common import (
    _get_connections,
    _get_depends_on,
    _get_story_scenes,
    _check_variable_injection,
)


def _p2_missing(issues: list[Issue], ref_id: str, nid: str, fld: str) -> None:
    """Append the canonical Pass 2 "referenced node does not exist" block."""
    issues.append(Issue(
        node_id=nid, pass_num=2, field=fld, severity="block",
        reason=f"referenced node '{ref_id}' does not exist in the universe",
    ))


def _p2_check_scene_refs(node_id: str, h: dict, nodes: dict[str, NodeFile],
                         issues: list[Issue]) -> None:
    """Scene primary/secondary character, location, and object references."""
    for fld in ("primary_character", "location", "object"):
        ref = h.get(fld)
        if ref and ref not in nodes:
            _p2_missing(issues, ref, node_id, fld)
    for ref in h.get("secondary_characters", []):
        if ref not in nodes:
            _p2_missing(issues, ref, node_id, "secondary_characters")


def _p2_check_story_refs(node_id: str, h: dict, status: str,
                         nodes: dict[str, NodeFile], issues: list[Issue]) -> None:
    """Story character reference and scene[] references (incl. stub policy)."""
    char_ref = h.get("character")
    if char_ref and char_ref not in nodes:
        _p2_missing(issues, char_ref, node_id, "character")

    for i, ref in enumerate(_get_story_scenes(h)):
        target = nodes.get(ref)
        if target is None:
            _p2_missing(issues, ref, node_id, f"scenes[{i}]")
            continue
        target_status = target.header.get("status", "active")
        if target_status == "stub":
            if status == "active":
                issues.append(Issue(
                    node_id=node_id, pass_num=2, field=f"scenes[{i}]",
                    severity="block",
                    reason=(
                        f"{ref} has status: stub; stub nodes may not appear "
                        f"in scenes[] of a story with status: active"
                    ),
                ))
            else:
                issues.append(Issue(
                    node_id=node_id, pass_num=2, field=f"scenes[{i}]",
                    severity="warn",
                    reason=(
                        f"{ref} has status: stub; stub in scenes[] of a "
                        f"draft story is permitted with a warning"
                    ),
                ))


def _p2_check_connection_refs(node_id: str, conns: dict,
                              nodes: dict[str, NodeFile], issues: list[Issue]) -> None:
    """Generic connection references shared by all node types."""
    for conn_key in ("follows_from", "leads_to", "contrasts_with",
                     "contradicts", "runs_parallel_to"):
        for ref in conns.get(conn_key, []):
            if ref not in nodes:
                _p2_missing(issues, ref, node_id, f"connections.{conn_key}")

    for ref in conns.get("rules_in_effect", []):
        if ref not in nodes:
            _p2_missing(issues, ref, node_id, "connections.rules_in_effect")

    # foreshadows — stub targets emit a warn, not a block
    for i, ref in enumerate(conns.get("foreshadows", [])):
        target = nodes.get(ref)
        if target is None:
            _p2_missing(issues, ref, node_id, f"connections.foreshadows[{i}]")
        elif target.header.get("status") == "stub":
            issues.append(Issue(
                node_id=node_id, pass_num=2, field=f"connections.foreshadows[{i}]",
                severity="warn",
                reason=(
                    f"referenced node '{ref}' has status: stub; "
                    f"foreshadows references are permitted for stub targets"
                ),
            ))


def _p2_check_object_refs(node_id: str, h: dict, conns: dict,
                          nodes: dict[str, NodeFile], issues: list[Issue]) -> None:
    """Object scenes, rules, and depends_on references."""
    for ref in conns.get("scenes", []):
        if ref not in nodes:
            _p2_missing(issues, ref, node_id, "connections.scenes")
    for ref in conns.get("rules", []):
        if ref not in nodes:
            _p2_missing(issues, ref, node_id, "connections.rules")
    for ref in _get_depends_on(h):
        if ref not in nodes:
            _p2_missing(issues, ref, node_id, "connections.depends_on")


def _p2_check_condition_refs(node_id: str, h: dict, conns: dict,
                             nodes: dict[str, NodeFile], issues: list[Issue]) -> None:
    """Condition satisfied_by references (header and connections forms)."""
    for ref in list(h.get("satisfied_by", []) or []) + list(conns.get("satisfied_by", []) or []):
        if ref not in nodes:
            _p2_missing(issues, ref, node_id, "satisfied_by")


def _p2_check_eval_result_refs(node_id: str, h: dict,
                               nodes: dict[str, NodeFile], issues: list[Issue]) -> None:
    """Eval result scene_id reference."""
    ref = h.get("scene_id")
    if ref and ref not in nodes:
        _p2_missing(issues, ref, node_id, "scene_id")


def run_pass2(nodes: dict[str, NodeFile], p1_issues: list[Issue]) -> list[Issue]:
    issues: list[Issue] = []
    p1_blocked = {i.node_id for i in p1_issues if i.severity == "block"}

    for node_id, node in nodes.items():
        if node_id in p1_blocked:
            continue
        h      = node.header
        ntype  = node.node_type
        status = h.get("status", "active")
        conns  = _get_connections(h)

        # Stub scenes have no reference obligations at all.
        if ntype == "scene":
            if status == "stub":
                continue
            _p2_check_scene_refs(node_id, h, nodes, issues)

        if ntype == "story":
            _p2_check_story_refs(node_id, h, status, nodes, issues)

        _p2_check_connection_refs(node_id, conns, nodes, issues)

        if ntype == "object":
            _p2_check_object_refs(node_id, h, conns, nodes, issues)

        # Rules: applies_to is informational metadata; coverage is checked in Pass 3.

        if ntype == "condition":
            _p2_check_condition_refs(node_id, h, conns, nodes, issues)

        if ntype == "eval_result":
            _p2_check_eval_result_refs(node_id, h, nodes, issues)

        # ── Variable injection resolution ────────────────────────────────────
        if status != "stub":
            issues.extend(_check_variable_injection(node, nodes))

    return issues
