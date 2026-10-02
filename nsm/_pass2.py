#!/usr/bin/env python3
# Copyright (c) 2026 Marc Gardiner. All rights reserved.
# SPDX-License-Identifier: LicenseRef-PolyForm-Internal-Use-1.0.0
# The engine is source-available for internal business use only.
# See LICENSE (engine) and docs/LICENSING.md (what each license covers).
"""
NSM Validator — Pass 2: Reference resolution.

run_pass2 verifies that every node reference resolves to a node that exists
in the universe, applying the stub-target policy for scenes[] and foreshadows.
"""

from ._node_io import Issue, NodeFile
from ._common import (
    _get_connections,
    _get_depends_on,
    _get_story_scenes,
    _check_variable_injection,
)
# Asked, never restated. Pass 2's rules are genuinely per-status — the stub-target
# policy and BR-DP2 retirement each name one status — which is why `_participation`
# exposes `is_stub` and `is_retired` beside `participates`: reading the field directly
# is how the same rule ends up written five different ways (BUG-01).
from ._participation import is_retired, is_stub


# ─── Reverse reference map (depth context) ───────────────────────────────────

def _build_reverse_ref_map(nodes: dict[str, NodeFile]) -> dict[str, list[str]]:
    """Build {target_id: [source_ids...]} — which nodes reference each target.

    Used by the --depth flag to append referencing-chain context to failure
    messages, helping authors trace broken references back to their origin.
    """
    rmap: dict[str, list[str]] = {}
    for src_id, node in nodes.items():
        h = node.header
        conns = h.get("connections", {}) or {}

        for fld in ("primary_character", "location", "object", "character"):
            ref = h.get(fld)
            if ref:
                rmap.setdefault(ref, []).append(src_id)

        for ref in _get_story_scenes(h):
            rmap.setdefault(ref, []).append(src_id)

        for ref in h.get("secondary_characters", []) or []:
            rmap.setdefault(ref, []).append(src_id)

        for conn_key in ("follows_from", "leads_to", "contrasts_with",
                         "contradicts", "runs_parallel_to", "foreshadows",
                         "scenes", "rules", "satisfied_by", "rules_in_effect",
                         "depends_on"):
            for ref in conns.get(conn_key, []) or []:
                rmap.setdefault(ref, []).append(src_id)

        ref = h.get("scene_id")
        if ref:
            rmap.setdefault(ref, []).append(src_id)

    return rmap


def _augment_issues_with_depth(
    issues: list[Issue], rev_map: dict[str, list[str]], depth: int
) -> None:
    """Append referencing-chain context to Pass 2 block issues (depth >= 2)."""
    for issue in issues:
        if issue.pass_num != 2 or issue.severity != "block":
            continue
        referencing = list(dict.fromkeys(
            s for s in rev_map.get(issue.node_id, []) if s != issue.node_id
        ))[:3]
        if not referencing:
            continue
        context = f"context: {issue.node_id} is referenced by {', '.join(referencing)}"
        if depth >= 3:
            second_hops = []
            for ref_src in referencing:
                srcs = [s for s in rev_map.get(ref_src, []) if s != ref_src][:2]
                if srcs:
                    second_hops.append(f"{ref_src} <- {', '.join(srcs)}")
            if second_hops:
                context += f"; chain: {'; '.join(second_hops)}"
        issue.reason = f"{issue.reason} ({context})"


def _p2_missing(issues: list[Issue], ref_id: str, nid: str, fld: str) -> None:
    """Append the canonical Pass 2 "referenced node does not exist" block."""
    issues.append(Issue(
        node_id=nid, pass_num=2, field=fld, severity="block",
        reason=f"referenced node '{ref_id}' does not exist in the universe",
    ))


def _p2_is_blank_ref(h: dict, fld: str) -> bool:
    """True when `fld` is present but null / empty / whitespace (BUG-A06).

    An absent key is Pass 1's finding (BR-S1) and is not repeated here; this catches the
    key-present-but-empty case that a bare `if ref:` used to skip silently.
    """
    return fld in h and (h[fld] is None or (isinstance(h[fld], str) and not h[fld].strip()))


def _p2_empty_ref(issues: list[Issue], nid: str, fld: str) -> None:
    """Append the Pass 2 block for a reference field that is present but empty."""
    issues.append(Issue(
        node_id=nid, pass_num=2, field=fld, severity="block",
        reason=f"reference field '{fld}' is empty — it must name an existing node",
    ))


def _p2_check_deprecated_ref(node_id: str, status: str, ref: str, fld: str,
                             nodes: dict[str, NodeFile], issues: list[Issue]) -> None:
    """BR-DP2. An active node still depending on a retired one.

    This is what keeps BR-DP1 honest. Excluding deprecated nodes from Pass 3 silences
    every check that would have noticed something still pointing at them, so without
    this, marking a node retired would quietly retire the findings about everything
    depending on it. Retirement is not done until nothing references it, and these
    warnings are the burn-down list.

    Warn, never block. Blocking would require every reference to be gone *before* the
    node could be marked retired — and that window is exactly when the node's status
    is lying about what the product still does.

    Only an `active` referrer is a finding: a deprecated node referencing another
    deprecated node is consistent retirement, and stub/draft referrers are excluded
    from outgoing reference obligations elsewhere.
    """
    if status != "active":
        return
    target = nodes.get(ref)
    if not is_retired(target):
        return
    issues.append(Issue(
        node_id=node_id, pass_num=2, field=fld, severity="warn",
        reason=(
            f"referenced node '{ref}' has status: deprecated but {node_id} is "
            f"active — retirement is not complete until nothing active references "
            f"it; retire this node too, or repoint it at a live node"
        ),
    ))


def _p2_check_scene_refs(node_id: str, h: dict, nodes: dict[str, NodeFile],
                         issues: list[Issue]) -> None:
    """Scene primary/secondary character, location, and object references."""
    status = h.get("status", "active")
    for fld in ("primary_character", "location", "object"):
        ref = h.get(fld)
        if _p2_is_blank_ref(h, fld):
            _p2_empty_ref(issues, node_id, fld)
        elif ref and ref not in nodes:
            _p2_missing(issues, ref, node_id, fld)
        elif ref:
            _p2_check_deprecated_ref(node_id, status, ref, fld, nodes, issues)
    for ref in h.get("secondary_characters") or []:
        if ref not in nodes:
            _p2_missing(issues, ref, node_id, "secondary_characters")
        else:
            _p2_check_deprecated_ref(node_id, status, ref, "secondary_characters",
                                     nodes, issues)


def _p2_check_story_refs(node_id: str, h: dict, status: str,
                         nodes: dict[str, NodeFile], issues: list[Issue]) -> None:
    """Story character reference and scene[] references (incl. stub policy)."""
    char_ref = h.get("character")
    # A non-string char_ref is BR-S23's job (Pass 1 blocks it before Pass 2 ever
    # runs); guarded here too so this function is safe to call on its own, not just
    # through the full pipeline (BUG-C06).
    if _p2_is_blank_ref(h, "character"):
        _p2_empty_ref(issues, node_id, "character")
    elif char_ref and isinstance(char_ref, str):
        if char_ref not in nodes:
            _p2_missing(issues, char_ref, node_id, "character")
        else:
            _p2_check_deprecated_ref(node_id, status, char_ref, "character", nodes, issues)

    for i, ref in enumerate(_get_story_scenes(h)):
        target = nodes.get(ref)
        if target is None:
            _p2_missing(issues, ref, node_id, f"scenes[{i}]")
            continue
        if is_retired(target):
            _p2_check_deprecated_ref(node_id, status, ref, f"scenes[{i}]", nodes, issues)
        if is_stub(target):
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
        # draft targets in scenes[] are permitted silently — normal working state.


def _p2_check_connection_refs(node_id: str, conns: dict,
                              nodes: dict[str, NodeFile], issues: list[Issue]) -> None:
    """Generic connection references shared by all node types."""
    for conn_key in ("follows_from", "leads_to", "contrasts_with",
                     "contradicts", "runs_parallel_to"):
        for ref in conns.get(conn_key) or []:
            if ref not in nodes:
                _p2_missing(issues, ref, node_id, f"connections.{conn_key}")

    for ref in conns.get("rules_in_effect") or []:
        if ref not in nodes:
            _p2_missing(issues, ref, node_id, "connections.rules_in_effect")

    # foreshadows — stub targets emit a warn, not a block
    for i, ref in enumerate(conns.get("foreshadows") or []):
        target = nodes.get(ref)
        if target is None:
            _p2_missing(issues, ref, node_id, f"connections.foreshadows[{i}]")
        elif is_stub(target):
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
    for ref in conns.get("scenes") or []:
        if ref not in nodes:
            _p2_missing(issues, ref, node_id, "connections.scenes")
    for ref in conns.get("rules") or []:
        if ref not in nodes:
            _p2_missing(issues, ref, node_id, "connections.rules")
    status = h.get("status", "active")
    for ref in _get_depends_on(h):
        if ref not in nodes:
            _p2_missing(issues, ref, node_id, "connections.depends_on")
        else:
            _p2_check_deprecated_ref(node_id, status, ref, "connections.depends_on",
                                     nodes, issues)


def _p2_check_condition_refs(node_id: str, h: dict, conns: dict,
                             nodes: dict[str, NodeFile], issues: list[Issue]) -> None:
    """Condition satisfied_by references (header and connections forms)."""
    status = h.get("status", "active")
    for ref in list(h.get("satisfied_by", []) or []) + list(conns.get("satisfied_by", []) or []):
        if ref not in nodes:
            _p2_missing(issues, ref, node_id, "satisfied_by")
        else:
            _p2_check_deprecated_ref(node_id, status, ref, "satisfied_by", nodes, issues)


def _p2_check_eval_result_refs(node_id: str, h: dict,
                               nodes: dict[str, NodeFile], issues: list[Issue]) -> None:
    """Eval result scene_id reference."""
    ref = h.get("scene_id")
    # A non-string ref is BR-S23's job (Pass 1 blocks it before Pass 2 ever runs);
    # guarded here too so this function is safe to call on its own, not just
    # through the full pipeline (BUG-C06).
    if _p2_is_blank_ref(h, "scene_id"):
        _p2_empty_ref(issues, node_id, "scene_id")
    elif ref and isinstance(ref, str) and ref not in nodes:
        _p2_missing(issues, ref, node_id, "scene_id")


def run_pass2(
    nodes: dict[str, NodeFile], p1_issues: list[Issue], depth: int = 1
) -> list[Issue]:
    issues: list[Issue] = []
    p1_blocked = {i.node_id for i in p1_issues if i.severity == "block"}

    for node_id, node in nodes.items():
        if node_id in p1_blocked:
            continue
        h      = node.header
        ntype  = node.node_type
        status = h.get("status", "active")
        conns  = _get_connections(h)

        # Stub and draft scenes have no primary_character/location/object
        # obligations — but their `connections` block is still checked below,
        # exactly as it is for a stub node of every other type (BUG-C03: a bare
        # `continue` here used to skip that check too, so a stub scene's broken
        # follows_from/contradicts/etc. reference went unreported).
        if ntype == "scene" and status not in ("stub", "draft"):
            _p2_check_scene_refs(node_id, h, nodes, issues)

        # Stories: scenes[] is always checked (stub/draft target policy runs inside).
        # Connection edge refs and field refs are skipped for draft stories.
        if ntype == "story":
            _p2_check_story_refs(node_id, h, status, nodes, issues)

        if status != "draft":
            _p2_check_connection_refs(node_id, conns, nodes, issues)

        if ntype == "object" and status != "draft":
            _p2_check_object_refs(node_id, h, conns, nodes, issues)

        # Rules: applies_to is informational metadata; coverage is checked in Pass 3.

        if ntype == "condition" and status != "draft":
            _p2_check_condition_refs(node_id, h, conns, nodes, issues)

        if ntype == "eval_result" and status != "draft":
            _p2_check_eval_result_refs(node_id, h, nodes, issues)

        # ── Variable injection resolution ────────────────────────────────────
        if status not in ("stub", "draft"):
            issues.extend(_check_variable_injection(node, nodes))

    if depth >= 2:
        rev_map = _build_reverse_ref_map(nodes)
        _augment_issues_with_depth(issues, rev_map, depth)

    return issues
