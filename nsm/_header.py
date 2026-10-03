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

_DOTTED_NUMBER = re.compile(r"\d+(?:\.\d+)*")


def _milestone_key(s: str) -> tuple:
    """The sort key for a milestone string. Equal keys are the same milestone (BR-I17).

    A milestone is a dotted release number with an optional pre-release suffix after
    the first `-` (`v1.2`, `v2.0-rc1`). Three rules, each of which the old
    token-list comparison got wrong (BUG-A08, BUG-A09):

      * Trailing `.0` parts are insignificant, so `v1` and `v1.0` are one milestone.
        Comparing the raw lists put the shorter one *before* the longer one, so
        `--as-of v1` stubbed out every node milestoned `v1.0`.
      * A pre-release sorts *before* its own release, so `v2.0-rc1` ships with `v2.0`.
        The old comparison ranked the longer list higher, which excluded a release's
        own candidates from that release.
      * A label that is not a dotted number (`Phase-2`) cannot be ordered numerically;
        it is ordered by its tokens, after every numeric milestone.

    Blank is not handled here: it means evergreen, which `_milestone_le` answers.
    """
    s = str(s).strip()
    if s[:1] in ("v", "V"):
        s = s[1:]
    base, _, pre = s.partition("-")
    if _DOTTED_NUMBER.fullmatch(base):
        release = [int(p) for p in base.split(".")]
        while release and release[-1] == 0:
            release.pop()
        # (1,) sorts after any (0, ...), so a bare release follows its pre-releases.
        pre_key = ((0, tuple((0, int(t)) if t.isdigit() else (1, t.lower())
                             for t in re.findall(r"\d+|[A-Za-z]+", pre))) if pre else (1,))
        return (0, tuple(release), pre_key)
    tokens = tuple((0, int(t)) if t.isdigit() else (1, t.lower())
                   for t in re.findall(r"\d+|[A-Za-z]+", s))
    return (1, tokens, (1,))


def _milestone_le(a: str, b: str) -> bool:
    """Return True if milestone a is less than or equal to milestone b.

    A blank `a` is evergreen — available at every milestone — so it is always <= b.
    That is the one answer `--as-of`, forward coherence and the boundary report share
    (BUG-A15); the boundary report used to read a blank as later than everything.
    """
    if not str(a or "").strip():
        return True
    if not str(b or "").strip():
        return False
    return _milestone_key(a) <= _milestone_key(b)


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
