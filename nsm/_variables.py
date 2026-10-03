#!/usr/bin/env python3
# Copyright (c) 2026 Marc Gardiner. All rights reserved.
# SPDX-License-Identifier: LicenseRef-PolyForm-Internal-Use-1.0.0
# The engine is source-available for internal business use only.
# See LICENSE (engine) and docs/LICENSING.md (what each license covers).
"""
NSM — deterministic {{scope.field}} variable resolution (Pass 2).

Resolution rules are specified in nsm/meta.variable-injection.yaml. Split out
of _common.py; every public name is re-exported there.
"""

import re

from ._node_io import Issue, NodeFile


# ─── Variable injection ──────────────────────────────────────────────────────

_VAR_TOKEN_RE = re.compile(r"\{\{([a-zA-Z0-9_.]+)\}\}")


def _resolve_var_path(src, rest: list[str], nodes: dict[str, "NodeFile"]):
    """Traverse `rest` over `src`. If a segment lands on a string that is a
    known node ID and more segments remain, dereference it to that node's
    header and continue (the corpus chains IDs, e.g.
    secondary_characters.0.name → character node → its name)."""
    cur = src
    for seg in rest:
        if isinstance(cur, str) and cur in nodes:
            cur = nodes[cur].header
        if isinstance(cur, list):
            if not re.fullmatch(r"\d+", seg):
                return (False, None)
            idx = int(seg)
            if idx >= len(cur):
                return (False, None)
            cur = cur[idx]
        elif isinstance(cur, dict):
            if seg not in cur:
                return (False, None)
            cur = cur[seg]
        else:
            return (False, None)
    return (True, cur)


def _check_variable_injection(
    node: "NodeFile", nodes: dict[str, "NodeFile"]
) -> list[Issue]:
    """Deterministic {{scope.field}} resolution per meta.variable-injection.yaml.

    Emits a Pass 2 *warning* (not a block) for an unresolvable token. It is a
    warning rather than a merge gate because single-segment tokens are a
    legitimate authoring-placeholder convention and a hard block would be
    impractical against the existing corpus — see meta.variable-injection.yaml
    failure_behaviour.
    """
    issues: list[Issue] = []
    h = node.header
    crefs = h.get("context_refs", {}) or {}
    for tok in _VAR_TOKEN_RE.findall(node.prose):
        segs = tok.split(".")
        # Single-segment tokens are scene-local narrative placeholders, not
        # structured variables (the spec format is scope.field) — skip them.
        if len(segs) < 2:
            continue
        if len(segs) > 5:
            issues.append(Issue(
                node_id=node.node_id, pass_num=2, field="prose", severity="warn",
                reason=f"variable {{{{{tok}}}}} exceeds the 5-segment depth limit",
            ))
            continue
        scope, rest = segs[0], segs[1:]
        src = None
        if scope == "self":
            src = h
        elif scope == "character":
            ref = h.get("primary_character") or h.get("character")
            src = nodes[ref].header if ref in nodes else None
        elif scope == "primary_character":
            ref = h.get("primary_character")
            src = nodes[ref].header if ref in nodes else None
        elif scope == "secondary_characters":
            src, rest = h.get("secondary_characters") or [], rest
        elif scope in ("location", "object"):
            ref = h.get(scope)
            src = nodes[ref].header if ref in nodes else None
        elif scope == "preconditions":
            src = h.get("preconditions") or []
        elif scope == "connections":
            src = h.get("connections") or {}
        elif scope in crefs:
            ref = crefs[scope]
            src = nodes[ref].header if ref in nodes else None
        elif scope in h:
            src = {scope: h[scope]}
            rest = [scope] + rest
        if src is None:
            issues.append(Issue(
                node_id=node.node_id, pass_num=2, field="prose", severity="warn",
                reason=(
                    f"unresolved variable {{{{{tok}}}}}: scope '{scope}' is not "
                    f"available in {node.node_type} {node.node_id}"
                ),
            ))
            continue
        ok, _ = _resolve_var_path(src, rest, nodes)
        if not ok:
            issues.append(Issue(
                node_id=node.node_id, pass_num=2, field="prose", severity="warn",
                reason=(
                    f"unresolved variable {{{{{tok}}}}}: path does not resolve "
                    f"against the {scope} source"
                ),
            ))
    return issues
