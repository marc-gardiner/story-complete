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

from typing import Optional

from ._node_io import Issue, NodeFile
from ._common import _get_outcome_ids, _get_story_scenes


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


def _subject_ids(assertion: dict) -> list:
    """Every node ID an assertion makes a claim about: `subject`, `subjects[]`, `nodes[]`.

    `target` and `via` are values compared against a field, not nodes, so they are not
    subjects. Non-strings are returned as-is so the caller can report them rather than
    crash on an unhashable lookup.
    """
    ids: list = []
    if assertion.get("subject"):
        ids.append(assertion["subject"])
    for key in ("subjects", "nodes"):
        value = assertion.get(key) or []
        ids.extend(value if isinstance(value, list) else [value])
    return ids


def _unresolved_subjects(const_node: NodeFile, aid: str, assertion: dict,
                         nodes: dict[str, NodeFile]) -> list[Issue]:
    """BR-A1. A subject that is not a node makes the assertion a silent no-op.

    Every branch below opens with `if subj_node is None: continue`, so a subject that
    was renamed, deleted or mistyped turned a claim someone chose to make into nothing,
    and Pass 4 reported pass (BUG-A12). One check ahead of the dispatch covers every
    assertion type and cannot drift per branch.
    """
    return [
        Issue(
            node_id=const_node.node_id, pass_num=4, field=f"assertion.{aid}",
            severity="block",
            reason=(
                f"[{aid}] names '{subj}', which is not a node in this universe — the "
                f"assertion cannot be evaluated against it (BR-A1)"
            ),
        )
        for subj in _subject_ids(assertion)
        if not isinstance(subj, str) or subj not in nodes
    ]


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

        issues.extend(_unresolved_subjects(const_node, aid, assertion, nodes))
        if any(not isinstance(s, str) for s in _subject_ids(assertion)):
            continue  # reported above; every branch below uses the ID as a dict key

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
                    listed = list(assertion.get("nodes") or [])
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

        # ── anything else ────────────────────────────────────────────────────
        # BR-S17 blocks an unregistered type at Pass 1, and Pass 1 failing skips this
        # pass — so through the pipeline this is unreachable. It is here for a direct
        # caller: an assertion no branch handles must never be a silent no-op (BUG-A13).
        else:
            issues.append(Issue(
                node_id=const_node.node_id, pass_num=4, field=field, severity="block",
                reason=(
                    f"[{aid}] has type '{atype}', which no Pass 4 assertion handles — "
                    f"it was not evaluated"
                ),
            ))

    return issues
