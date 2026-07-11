#!/usr/bin/env python3
# Copyright (c) 2026 Marc Gardiner. All rights reserved.
# SPDX-License-Identifier: LicenseRef-PolyForm-Internal-Use-1.0.0
# The engine is source-available for internal business use only.
# See LICENSE (engine) and docs/LICENSING.md (what each license covers).
"""
Pass 3 — Arc health checks (DEEP framework).

D1  deep.d-stub-at-top        — arc's first 2 stories have status: stub
D2  deep.e-unestimateable-arc — every story in arc lacks world_effects
D3  deep.p-no-ordering        — no follows_from ordering between constituent stories
"""

import sys as _sys
from pathlib import Path as _Path

_HERE = _Path(__file__).resolve().parent
if str(_HERE) not in _sys.path:
    _sys.path.insert(0, str(_HERE))

from _node_io import Issue, NodeFile
from _common import _get_connections


def _p3_check_deep_d_stub_at_top(
    arcs: dict[str, NodeFile],
    nodes: dict[str, NodeFile],
    issues: list[Issue],
) -> None:
    """D1. Warn when any of an arc's first 2 stories have status: stub.

    An arc whose foundational stories are unstarted cannot be assessed for
    shape, scope, or sequencing. Fires once per arc; skipped for arcs with
    fewer than 2 stories.
    """
    for arc_id, arc_node in arcs.items():
        story_ids = arc_node.header.get("stories") or []
        if len(story_ids) < 2:
            continue
        stub_count = sum(
            1 for sid in story_ids[:2]
            if (n := nodes.get(sid)) is not None and n.header.get("status") == "stub"
        )
        if stub_count:
            issues.append(Issue(
                node_id=arc_id, pass_num=3,
                field="stories[0]",
                severity="warn",
                reason=(
                    f"{stub_count} of the first 2 arc stories "
                    f"{'has' if stub_count == 1 else 'have'} status: stub — "
                    f"arc shape cannot be assessed until foundational stories "
                    f"are authored (DEEP D criterion)"
                ),
            ))


def _p3_check_deep_e_unestimateable_arc(
    arcs: dict[str, NodeFile],
    nodes: dict[str, NodeFile],
    issues: list[Issue],
) -> None:
    """D2. Warn when every story in an arc lacks world_effects.

    An arc where no story declares its output on world state cannot be
    estimated or confirmed done. Fires once per arc; only checks stories
    that exist in nodes.
    """
    for arc_id, arc_node in arcs.items():
        story_ids = arc_node.header.get("stories") or []
        present = [nodes[sid] for sid in story_ids if sid in nodes]
        if not present:
            continue
        if all(not n.header.get("world_effects") for n in present):
            issues.append(Issue(
                node_id=arc_id, pass_num=3,
                field="stories[*].world_effects",
                severity="warn",
                reason=(
                    f"all {len(present)} {'story' if len(present) == 1 else 'stories'} "
                    f"in arc lack world_effects — arc scope and completion "
                    f"cannot be estimated (DEEP E criterion)"
                ),
            ))


def _p3_check_deep_p_no_ordering(
    arcs: dict[str, NodeFile],
    nodes: dict[str, NodeFile],
    issues: list[Issue],
) -> None:
    """D3. Warn when no follows_from ordering exists between arc constituent stories.

    An arc whose stories share no ordering edges leaves execution sequence
    undefined. Fires once per arc; skipped for arcs with fewer than 2 stories.
    """
    for arc_id, arc_node in arcs.items():
        story_ids = arc_node.header.get("stories") or []
        arc_story_set = set(story_ids)
        if len(arc_story_set) < 2:
            continue
        has_ordering = any(
            any(ref in arc_story_set for ref in _get_connections(nodes[sid].header).get("follows_from", []))
            for sid in story_ids
            if sid in nodes
        )
        if not has_ordering:
            issues.append(Issue(
                node_id=arc_id, pass_num=3,
                field="connections.follows_from",
                severity="warn",
                reason=(
                    "arc constituent stories declare no follows_from ordering "
                    "between each other — arc execution sequence is undefined "
                    "(DEEP P criterion)"
                ),
            ))
