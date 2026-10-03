#!/usr/bin/env python3
# Copyright (c) 2026 Marc Gardiner. All rights reserved.
# SPDX-License-Identifier: LicenseRef-PolyForm-Internal-Use-1.0.0
# The engine is source-available for internal business use only.
# See LICENSE (engine) and docs/LICENSING.md (what each license covers).
"""
NSM — node header field accessors and the milestone filter.

Small, pure readers over a node's JSON header dict: scenes, connections,
scene types, coverage roles, preconditions, outcomes. Split out of
_common.py; every public name is re-exported there.
"""

import re
from dataclasses import replace as dc_replace
from typing import Optional

from ._node_io import NodeFile
from ._meta import _load_schema_enums


# ─── Header field helpers ────────────────────────────────────────────────────

def _get_story_scenes(h: dict) -> list[str]:
    """Return the scenes list, checking both top-level and connections.scenes."""
    top = h.get("scenes")
    if top:
        return list(top)
    return list((h.get("connections") or {}).get("scenes") or [])


def _get_connections(h: dict) -> dict:
    return h.get("connections", {}) or {}


def _get_scene_types(h: dict) -> list[str]:
    """Normalise scene_type to a list (it may be a string or a list)."""
    st = h.get("scene_type")
    if st is None:
        return []
    return st if isinstance(st, list) else [st]


# Fallback for the coverage_role enum — used when meta.schema.yaml is unreadable.
# Authoritative values live in nsm/meta.schema.yaml § enum_values.coverage_role.
_FALLBACK_COVERAGE_ROLES = frozenset({
    "happy-path", "adversarial", "edge-case", "discovery", "decision",
})


def _get_valid_coverage_roles() -> frozenset:
    vals = _load_schema_enums().get("coverage_role")
    return frozenset(vals) if vals else _FALLBACK_COVERAGE_ROLES


def _get_coverage_roles(h: dict) -> set[str]:
    """Effective coverage roles for a scene: the coverage_role field
    (schema v1.10, string or list), plus any legacy semantic values carried
    inside scene_type (deprecated compound convention, honoured so pre-v1.10
    nodes validate unchanged)."""
    roles: set[str] = set()
    cr = h.get("coverage_role")
    if cr:
        roles.update(cr if isinstance(cr, list) else [cr])
    valid = _get_valid_coverage_roles()
    roles.update(t for t in _get_scene_types(h) if t in valid)
    return roles


def _get_preconditions(h: dict) -> list:
    return h.get("preconditions", []) or []


def _get_rules_in_effect(h: dict) -> list[str]:
    return _get_connections(h).get("rules_in_effect", []) or []


def _get_depends_on(h: dict) -> list[str]:
    return list(h.get("depends_on") or []) + \
           list((_get_connections(h)).get("depends_on") or [])


def _get_outcome_ids(h: dict) -> tuple[list[str], dict]:
    wc_ids = [e.get("id") for e in (h.get("world_change") or []) if isinstance(e, dict)]
    obj_outcomes = h.get("outcomes") or {}
    return wc_ids, obj_outcomes


def _is_typed_precondition(p) -> bool:
    return isinstance(p, dict) and "source" in p and "outcome" in p


def normalize_outcome_id(value: object) -> str:
    """The comparison form of an outcome ID: hyphens and underscores are the same.

    Authors write `house-built` in one place and `house_built` in another, and the
    graph is the same graph either way — so the engine compares the normalised forms.

    **One implementation, applied to both sides, always.** This was a `_norm = lambda`
    defined identically in three files, and the copies drifted: Pass 3 normalised both
    sides of the comparison, while `serialize._resolve_preconditions` normalised only
    the key it looked up and then indexed a dict whose keys were raw. Every kebab-case
    object outcome therefore validated clean and serialized `resolved: null` (BUG-07),
    and the scene branch beside it normalised neither side (BUG-08). A rule that must
    hold on both sides of a comparison is exactly the rule that must not be copied.
    """
    return str(value).replace("-", "_")




# ─── Milestone helpers ────────────────────────────────────────────────────────

def _milestone_parts(s: str) -> list:
    """Split a milestone string into comparable parts."""
    s = s.strip().lstrip("vV")
    parts = []
    for p in re.split(r"[.\-]", s):
        try:
            parts.append((0, int(p)))
        except ValueError:
            parts.append((1, p.lower()))
    return parts


def _milestone_le(a: str, b: str) -> bool:
    """Return True if milestone a is less than or equal to milestone b."""
    return _milestone_parts(a) <= _milestone_parts(b)


def apply_milestone_filter(nodes: dict[str, NodeFile], as_of: str) -> dict[str, NodeFile]:
    """Return nodes with future-milestone nodes' status overridden to stub."""
    result: dict[str, NodeFile] = {}
    for nid, node in nodes.items():
        milestone = node.header.get("milestone")
        if milestone and not _milestone_le(str(milestone), as_of):
            new_header = {k: v for k, v in node.header.items()
                          if k not in ("world_change", "outcomes")}
            new_header["status"] = "stub"
            result[nid] = dc_replace(node, header=new_header)
        else:
            result[nid] = node
    return result
