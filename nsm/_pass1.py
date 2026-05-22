#!/usr/bin/env python3
# Copyright (c) 2026 Marc Gardiner. All rights reserved.
# Proprietary and confidential. See LICENSE in the project root.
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
    VALID_STATUSES,
    TYPE_PREFIXES,
    PASS1_REQUIRED,
    VALID_RULE_CATEGORIES,
    VALID_REVIEW_FREQUENCIES,
    VALID_UNIVERSE_ROLES,
    _infer_type_from_filename,
    _load_genre_profiles,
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
    status = h.get("status")
    if status is not None and status not in VALID_STATUSES:
        issues.append(Issue(
            node_id=node_id, pass_num=1, field="status", severity="block",
            reason=(
                f"status value '{status}' is not in the allowed set: "
                f"{sorted(VALID_STATUSES)}"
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
    for rf in PASS1_REQUIRED.get(ntype, []):
        if rf not in h:
            issues.append(Issue(
                node_id=node_id, pass_num=1, field=rf, severity="block",
                reason=f"required field '{rf}' is absent from JSON header",
            ))


def _p1_check_rule_enums(node_id: str, h: dict, issues: list[Issue]) -> None:
    """1f. Rule-specific enum checks for category and review_frequency."""
    cat = h.get("category")
    if cat and cat not in VALID_RULE_CATEGORIES:
        issues.append(Issue(
            node_id=node_id, pass_num=1, field="category", severity="block",
            reason=(
                f"category value '{cat}' is not in the allowed set: "
                f"{sorted(VALID_RULE_CATEGORIES)}"
            ),
        ))
    rev = h.get("review_frequency")
    if rev and rev not in VALID_REVIEW_FREQUENCIES:
        issues.append(Issue(
            node_id=node_id, pass_num=1, field="review_frequency", severity="block",
            reason=(
                f"review_frequency value '{rev}' is not in the allowed set: "
                f"{sorted(VALID_REVIEW_FREQUENCIES)}"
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
    role = h.get("universe_role")
    if role is not None and role not in VALID_UNIVERSE_ROLES:
        issues.append(Issue(
            node_id=node_id, pass_num=1, field="universe_role", severity="block",
            reason=(
                f"universe_role '{role}' is not in the allowed set: "
                f"{sorted(VALID_UNIVERSE_ROLES)}"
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

        if ntype == "rule":
            _p1_check_rule_enums(node_id, h, issues)
        if ntype == "universe":
            _p1_check_universe_genre(node_id, h, issues)
            _p1_check_universe_role(node_id, h, issues)

    return issues
