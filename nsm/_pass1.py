#!/usr/bin/env python3
# Copyright (c) 2026 Marc Gardiner. All rights reserved.
# SPDX-License-Identifier: LicenseRef-PolyForm-Internal-Use-1.0.0
# The engine is source-available for internal business use only.
# See LICENSE (engine) and docs/LICENSING.md (what each license covers).
"""
NSM Validator — Pass 1: Schema conformance.

run_pass1 iterates every node once and dispatches to a set of small,
independently testable check helpers. Each helper takes the node identity
plus the shared issues list and appends any Issue it finds. Helpers are pure
with respect to validator state (they only read the node header) and do not
short-circuit each other, preserving the original linear behaviour exactly.
"""

import sys as _sys
from pathlib import Path as _Path

_HERE = _Path(__file__).resolve().parent
if str(_HERE) not in _sys.path:
    _sys.path.insert(0, str(_HERE))

from _node_io import Issue, NodeFile
from _common import (
    TYPE_PREFIXES,
    _get_pass1_required,
    _get_pass1_warn_required,
    CONNECTION_NON_GRAPH_KEYS,
    _infer_type_from_filename,
    _load_genre_profiles,
    _get_valid_statuses,
    _get_valid_universe_roles,
    _get_valid_rule_categories,
    _get_valid_review_frequencies,
    _load_valid_scene_types,
    _load_valid_connection_types,
    _get_valid_coverage_roles,
)


def _p1_check_id_prefix(node_id: str, filename: str, issues: list[Issue]) -> None:
    """1a. ID prefix must match the type inferred from the filename."""
    inferred = _infer_type_from_filename(filename)
    if inferred:
        expected_prefix = TYPE_PREFIXES[inferred]
        if not node_id.startswith(expected_prefix):
            issues.append(Issue(
                node_id=node_id, pass_num=1, field="id", severity="block",
                reason=(
                    f"id '{node_id}' does not match expected prefix '{expected_prefix}' "
                    f"for a {inferred} node "
                    f"(prefix inferred from filename {filename})"
                ),
            ))


def _p1_check_status(node_id: str, h: dict, issues: list[Issue]) -> None:
    """1b/1c. Status must be in the allowed set; stub status emits a warn."""
    valid = _get_valid_statuses()
    status = h.get("status")
    if status is not None and status not in valid:
        issues.append(Issue(
            node_id=node_id, pass_num=1, field="status", severity="block",
            reason=(
                f"status value '{status}' is not in the allowed set: "
                f"{sorted(valid)}"
            ),
        ))
    if status == "stub":
        issues.append(Issue(
            node_id=node_id, pass_num=1, field="status", severity="warn",
            reason=f"node {node_id} has status: stub — content not yet authored",
        ))


def _p1_check_pass_threshold(node_id: str, h: dict, issues: list[Issue]) -> None:
    """1d. pass_threshold must be a float in [0.0, 1.0] if present."""
    pt = h.get("pass_threshold")
    if pt is not None:
        try:
            pt_f = float(pt)
            if not (0.0 <= pt_f <= 1.0):
                raise ValueError
        except (TypeError, ValueError):
            issues.append(Issue(
                node_id=node_id, pass_num=1, field="pass_threshold", severity="block",
                reason=f"pass_threshold '{pt}' must be a float in [0.0, 1.0]",
            ))


def _p1_check_required_fields(node_id: str, ntype: str, h: dict, issues: list[Issue]) -> None:
    """1e. Required fields per node type must be present in the JSON header."""
    for rf in _get_pass1_required().get(ntype, []):
        if rf not in h:
            issues.append(Issue(
                node_id=node_id, pass_num=1, field=rf, severity="block",
                reason=f"required field '{rf}' is absent from JSON header",
            ))


def _p1_check_warn_fields(node_id: str, ntype: str, h: dict, issues: list[Issue]) -> None:
    """1e-warn. Warning-severity required fields per node type (BR-S14)."""
    for rf in _get_pass1_warn_required().get(ntype, []):
        if rf not in h:
            issues.append(Issue(
                node_id=node_id, pass_num=1, field=rf, severity="warn",
                reason=f"recommended field '{rf}' is absent from JSON header",
            ))


def _p1_check_rule_enums(node_id: str, h: dict, issues: list[Issue]) -> None:
    """1f. Rule-specific enum checks for category and review_frequency."""
    valid_cats = _get_valid_rule_categories()
    cat = h.get("category")
    if cat and cat not in valid_cats:
        issues.append(Issue(
            node_id=node_id, pass_num=1, field="category", severity="block",
            reason=(
                f"category value '{cat}' is not in the allowed set: "
                f"{sorted(valid_cats)}"
            ),
        ))
    valid_freqs = _get_valid_review_frequencies()
    rev = h.get("review_frequency")
    if rev and rev not in valid_freqs:
        issues.append(Issue(
            node_id=node_id, pass_num=1, field="review_frequency", severity="block",
            reason=(
                f"review_frequency value '{rev}' is not in the allowed set: "
                f"{sorted(valid_freqs)}"
            ),
        ))


def _p1_check_universe_genre(node_id: str, h: dict, issues: list[Issue]) -> None:
    """1g. Universe genre must be a registered profile."""
    genre = h.get("genre")
    if genre is not None:
        known = _load_genre_profiles()
        if known and genre not in known:
            issues.append(Issue(
                node_id=node_id, pass_num=1, field="genre", severity="block",
                reason=(
                    f"genre '{genre}' is not registered in meta.genre-profiles.yaml; "
                    f"known genres: {sorted(known.keys())}"
                ),
            ))


def _p1_check_universe_role(node_id: str, h: dict, issues: list[Issue]) -> None:
    """1h. Universe universe_role must be a recognised value."""
    valid = _get_valid_universe_roles()
    role = h.get("universe_role")
    if role is not None and role not in valid:
        issues.append(Issue(
            node_id=node_id, pass_num=1, field="universe_role", severity="block",
            reason=(
                f"universe_role '{role}' is not in the allowed set: "
                f"{sorted(valid)}"
            ),
        ))


def _p1_check_scene_type(node_id: str, h: dict, issues: list[Issue]) -> None:
    """1i. scene_type values must be registered in meta.story-taxonomy.yaml."""
    st = h.get("scene_type")
    if st is None:
        return
    values = [st] if isinstance(st, str) else list(st)
    valid = _load_valid_scene_types()
    if not valid:
        return  # meta file unreadable — skip to avoid false positives
    for v in values:
        if v not in valid:
            issues.append(Issue(
                node_id=node_id, pass_num=1, field="scene_type", severity="block",
                reason=(
                    f"scene_type value '{v}' is not registered in "
                    f"meta.story-taxonomy.yaml; valid types: {sorted(valid)}"
                ),
            ))


def _p1_check_coverage_role(node_id: str, h: dict, issues: list[Issue]) -> None:
    """1j. coverage_role values must be in the schema enum (BR-S16)."""
    cr = h.get("coverage_role")
    if cr is None:
        return
    values = [cr] if isinstance(cr, str) else list(cr)
    valid = _get_valid_coverage_roles()
    if not valid:
        return  # schema enum unreadable — skip to avoid false positives
    for v in values:
        if v not in valid:
            issues.append(Issue(
                node_id=node_id, pass_num=1, field="coverage_role", severity="block",
                reason=(
                    f"coverage_role value '{v}' is not in the allowed set: "
                    f"{sorted(valid)} (BR-S16)"
                ),
            ))


def _p1_check_character_gate(node_id: str, h: dict, issues: list[Issue]) -> None:
    """1k. character_gate must be an attribute expression, not a character node ID (BR-S8)."""
    gate = h.get("character_gate")
    if gate is None:
        return
    if isinstance(gate, str) and gate.startswith("character."):
        issues.append(Issue(
            node_id=node_id, pass_num=1, field="character_gate", severity="warn",
            reason=(
                f"character_gate value '{gate}' looks like a character node ID; "
                f"character_gate must reference a character attribute expression, "
                f"not a node ID (e.g. 'character.experience_level == \"senior\"')"
            ),
        ))


def _p1_check_connection_keys(node_id: str, h: dict, issues: list[Issue]) -> None:
    """1j. Every connections block key must be a registered type or known field."""
    conns = h.get("connections") or {}
    valid = _load_valid_connection_types()
    if not valid:
        return  # meta file unreadable — skip
    for key in conns:
        if key not in valid and key not in CONNECTION_NON_GRAPH_KEYS:
            issues.append(Issue(
                node_id=node_id, pass_num=1, field=f"connections.{key}", severity="warn",
                reason=(
                    f"connection key '{key}' is not registered in "
                    f"meta.connection-types.yaml; known types: {sorted(valid)}"
                ),
            ))


def run_pass1(nodes: dict[str, NodeFile]) -> list[Issue]:
    issues: list[Issue] = []

    for node_id, node in nodes.items():
        h        = node.header
        ntype    = node.node_type
        filename = node.filename

        _p1_check_id_prefix(node_id, filename, issues)
        _p1_check_status(node_id, h, issues)
        _p1_check_pass_threshold(node_id, h, issues)
        _p1_check_required_fields(node_id, ntype, h, issues)
        _p1_check_warn_fields(node_id, ntype, h, issues)
        _p1_check_connection_keys(node_id, h, issues)

        if ntype == "scene":
            _p1_check_scene_type(node_id, h, issues)
            _p1_check_coverage_role(node_id, h, issues)
            _p1_check_character_gate(node_id, h, issues)
        if ntype == "rule":
            _p1_check_rule_enums(node_id, h, issues)
        if ntype == "universe":
            _p1_check_universe_genre(node_id, h, issues)
            _p1_check_universe_role(node_id, h, issues)

    return issues
