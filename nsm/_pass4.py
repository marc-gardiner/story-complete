#!/usr/bin/env python3
# Copyright (c) 2026 Marc Gardiner. All rights reserved.
# SPDX-License-Identifier: LicenseRef-PolyForm-Internal-Use-1.0.0
# The engine is source-available for internal business use only.
# See LICENSE (engine) and docs/LICENSING.md (what each license covers).
"""
NSM Validator — Pass 4: Universe fixture assertions.

run_pass_4 loads the universe. node for this universe and executes each
assertion in assertions[] against the live node files.
"""

import sys as _sys
from pathlib import Path as _Path

_HERE = _Path(__file__).resolve().parent
if str(_HERE) not in _sys.path:
    _sys.path.insert(0, str(_HERE))

from typing import Optional

from _node_io import Issue, NodeFile
from _common import _get_outcome_ids, _get_story_scenes


def _traverse_field(header: dict, field_path: str):
    """Walk a dot-separated path in header. Returns the value or None."""
    current = header
    for part in field_path.split("."):
        if not isinstance(current, dict):
            return None
        current = current.get(part)
        if current is None:
            return None
    return current


def run_pass_4(nodes: dict[str, NodeFile]) -> list[Issue]:
    """
    Pass 4 — Universe Fixture Assertions.
    Loads the universe. node for this universe and executes each
    assertion in assertions[] against the live node files.
    """
    issues: list[Issue] = []

    universe_nodes = [n for n in nodes.values() if n.node_type == "universe"]
    if not universe_nodes:
        return issues  # no universe node — pass silently

    const_node = universe_nodes[0]
    assertions = const_node.header.get("assertions") or []

    stories = {nid: n for nid, n in nodes.items() if n.node_type == "story"}

    for assertion in assertions:
        if not isinstance(assertion, dict):
            continue
        atype = assertion.get("type", "")
        aid   = assertion.get("id", "unknown")
        field = f"assertion.{aid}"

        # ── all_reference ────────────────────────────────────────────────────
        if atype == "all_reference":
            for subj_id in (assertion.get("subjects") or []):
                subj_node = nodes.get(subj_id)
                if subj_node is None:
                    continue
                value = _traverse_field(subj_node.header, assertion.get("field", ""))
                target = assertion.get("target", "")
                if not isinstance(value, list) or target not in value:
                    issues.append(Issue(
                        node_id=subj_id, pass_num=4, field=field, severity="block",
                        reason=(
                            f"[{aid}] {subj_id}.{assertion.get('field')} does not "
                            f"contain required value '{target}'"
                        ),
                    ))

        # ── field_unique ─────────────────────────────────────────────────────
        elif atype == "field_unique":
            seen: dict = {}
            for subj_id in (assertion.get("subjects") or []):
                subj_node = nodes.get(subj_id)
                if subj_node is None:
                    continue
                val = _traverse_field(subj_node.header, assertion.get("field", ""))
                key = repr(val)
                if key in seen:
                    issues.append(Issue(
                        node_id=subj_id, pass_num=4, field=field, severity="block",
                        reason=(
                            f"[{aid}] field '{assertion.get('field')}' value "
                            f"{repr(val)} is not unique — also found on {seen[key]}"
                        ),
                    ))
                else:
                    seen[key] = subj_id

        # ── field_ordered ────────────────────────────────────────────────────
        elif atype == "field_ordered":
            prev_val: Optional[float] = None
            prev_id: str = ""
            for subj_id in (assertion.get("subjects") or []):
                subj_node = nodes.get(subj_id)
                if subj_node is None:
                    continue
                raw = _traverse_field(subj_node.header, assertion.get("field", ""))
                try:
                    val = float(raw)
                except (TypeError, ValueError):
                    continue
                if prev_val is not None and val <= prev_val:
                    issues.append(Issue(
                        node_id=subj_id, pass_num=4, field=field, severity="block",
                        reason=(
                            f"[{aid}] field '{assertion.get('field')}' is not strictly "
                            f"ascending: {prev_id}={prev_val} >= {subj_id}={val}"
                        ),
                    ))
                prev_val = val
                prev_id  = subj_id

        # ── outcome_exists ───────────────────────────────────────────────────
        elif atype == "outcome_exists":
            subj_id = assertion.get("subject", "")
            outcome = assertion.get("outcome", "")
            subj_node = nodes.get(subj_id)
            if subj_node is not None:
                wc_ids, obj_outcomes = _get_outcome_ids(subj_node.header)
                if outcome not in wc_ids and outcome not in obj_outcomes:
                    issues.append(Issue(
                        node_id=subj_id, pass_num=4, field=field, severity="block",
                        reason=(
                            f"[{aid}] {subj_id} does not declare outcome '{outcome}' "
                            f"in world_change[] or outcomes{{}}"
                        ),
                    ))

        # ── outcome_absent ───────────────────────────────────────────────────
        elif atype == "outcome_absent":
            subj_id = assertion.get("subject", "")
            outcome = assertion.get("outcome", "")
            subj_node = nodes.get(subj_id)
            if subj_node is not None:
                wc_ids, obj_outcomes = _get_outcome_ids(subj_node.header)
                if outcome in wc_ids or outcome in obj_outcomes:
                    issues.append(Issue(
                        node_id=subj_id, pass_num=4, field=field, severity="block",
                        reason=(
                            f"[{aid}] {subj_id} declares outcome '{outcome}' "
                            f"but this outcome must be absent"
                        ),
                    ))

        # ── mutual_exclusion ─────────────────────────────────────────────────
        elif atype == "mutual_exclusion":
            node_set = set(assertion.get("nodes") or [])
            if len(node_set) < 2:
                continue
            for story_id, story_node in stories.items():
                story_scenes = set(_get_story_scenes(story_node.header))
                if node_set.issubset(story_scenes):
                    listed = list(assertion.get("nodes", []))
                    issues.append(Issue(
                        node_id=story_id, pass_num=4, field=field, severity="block",
                        reason=(
                            f"[{aid}] story contains all of {listed} — "
                            f"these scenes are mutually exclusive and must not "
                            f"appear together in a single story"
                        ),
                    ))

        # ── complete_cluster ─────────────────────────────────────────────────
        elif atype == "complete_cluster":
            subjects = assertion.get("subjects") or []
            subject_set = set(subjects)
            via_field   = assertion.get("via", "")
            for subj_id in subjects:
                subj_node = nodes.get(subj_id)
                if subj_node is None:
                    continue
                via_value = _traverse_field(subj_node.header, via_field) or []
                if not isinstance(via_value, list):
                    via_value = [via_value]
                missing = subject_set - {subj_id} - set(via_value)
                if missing:
                    issues.append(Issue(
                        node_id=subj_id, pass_num=4, field=field, severity="block",
                        reason=(
                            f"[{aid}] {subj_id}.{via_field} does not include all "
                            f"cluster members; missing: {sorted(missing)}"
                        ),
                    ))

    return issues
