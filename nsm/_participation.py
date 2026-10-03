#!/usr/bin/env python3
# Copyright (c) 2026 Marc Gardiner. All rights reserved.
# SPDX-License-Identifier: LicenseRef-PolyForm-Internal-Use-1.0.0
# The engine is source-available for internal business use only.
# See LICENSE (engine) and docs/LICENSING.md (what each license covers).
"""
NSM — node participation (BR-ST6, BR-DP1).

One answer to *does this node participate in semantic checking?*

Before this module the question had **five** answers spread over 28 predicates:
`not in ("stub","draft","deprecated")`, `not in ("stub","draft")`, `== "stub"`,
`!= "draft"`, and `frozenset({"stub","deprecated"})` in the Continuity tools. They
disagreed, and the disagreement was not theoretical:

  * BR-DP1 — Pass 3's partition omitted `deprecated`, so a retired object still
    demanded a scene and, silently, a retired scene still satisfied coverage for a
    live one.
  * BR-DP1 *again* — the fix landed on the partition, but 25 of the 40 Pass 3 checks
    are handed the unpartitioned node dict and re-filter on `== "stub"` alone. A
    deprecated scene in an active story's `scenes[]` was still being blocked for an
    orphaned precondition the morning after the rule shipped.

The lesson in both is the same: a rule stated once and transcribed by hand into
twenty-five places is not enforced, it is merely hoped for. So the predicate lives
here, it is derived from the schema's own semantics blocks rather than restated, and
checks ask rather than remember.

**The exclusion is two-directional and that is the whole point.** A non-participating
node is not *held to* a check, and it does not *satisfy* one for anything still live.
Getting only the first half is what made the BR-DP1 coverage bug silent.
"""

from typing import TYPE_CHECKING, Optional

if TYPE_CHECKING:  # pragma: no cover - typing only
    from ._node_io import NodeFile

from ._meta import _NSM_DIR, _load_yaml_sections


# The status a node has when it does not say. Authoring convention, not a default
# in the schema sense: a node with no status is being treated as finished, which is
# the reading that makes an omission fail loudly rather than pass quietly.
_ASSUMED_STATUS = "active"

# Fallback if the schema's semantics blocks cannot be read. Deliberately matches the
# post-BR-DP1 truth rather than the historical behaviour: if the meta files are
# unreadable the engine has bigger problems, and the safe answer to "does this
# retired node participate?" is no.
_FALLBACK_NON_PARTICIPATING = frozenset({"stub", "draft", "deprecated"})

_CACHE: Optional[frozenset] = None


def _non_participating_statuses() -> frozenset:
    """Statuses excluded from semantic checking, read from the schema.

    `stub_semantics` and `deprecated_semantics` each declare `validation_rules.pass_3.result`.
    Where that is `skip`, the status does not participate. `draft` has no semantics block
    of its own — it is excluded by the same reasoning (authoring in progress declares no
    settled behaviour) and is named here because there is nowhere in the schema to read
    it from. That asymmetry is worth a note rather than a silent hardcode: if `draft`
    ever gains a semantics block, this function should read it and drop the literal.
    """
    global _CACHE
    if _CACHE is not None:
        return _CACHE

    excluded = {"draft"}
    try:
        schema = _load_yaml_sections(_NSM_DIR / "meta.schema.yaml")
        for block in ("stub_semantics", "deprecated_semantics"):
            spec = schema.get(block) or {}
            rules = (spec.get("validation_rules") or {}).get("pass_3") or {}
            if rules.get("result") == "skip":
                # stub_semantics -> "stub", deprecated_semantics -> "deprecated"
                excluded.add(block.rsplit("_semantics", 1)[0])
    except Exception:
        _CACHE = _FALLBACK_NON_PARTICIPATING
        return _CACHE

    _CACHE = frozenset(excluded)
    return _CACHE


def header_status(header: dict) -> str:
    """A header's status, with the assumed value applied consistently.

    For a caller holding a header rather than a NodeFile. `status: null` is an absent
    status here, exactly as it is in `node_status` — `header.get("status", "active")`
    returns None for a present-but-null key, and the four Pass 2 sites that read it that
    way silently skipped BR-DP2 for such a node (BUG-A10).
    """
    return header.get("status") or _ASSUMED_STATUS


def node_status(node: "NodeFile") -> str:
    """The node's status, with the assumed value applied consistently."""
    return header_status(node.header)


def participates(node: Optional["NodeFile"]) -> bool:
    """Does this node take part in semantic (Pass 3) checking?

    `None` is False so callers can write `if not participates(nodes.get(ref))` and
    handle a missing reference and an excluded one the same way — Pass 2 has already
    reported the missing one, and neither can carry an assertion.
    """
    if node is None:
        return False
    return node_status(node) not in _non_participating_statuses()


def participating(nodes: dict[str, "NodeFile"]) -> dict[str, "NodeFile"]:
    """The subset of `nodes` that participates, insertion order preserved."""
    return {nid: n for nid, n in nodes.items() if participates(n)}


def is_retired(node: Optional["NodeFile"]) -> bool:
    """Retired specifically — history rather than intent (BR-DP2 needs the distinction).

    Participation collapses stub, draft and deprecated into one answer, which is right
    for semantic checking and wrong for reference reporting: telling an author their
    active scene points at "a non-participating node" says nothing about what to do.
    BR-DP2 needs to name retirement.
    """
    return node is not None and node_status(node) == "deprecated"


def is_stub(node: Optional["NodeFile"]) -> bool:
    """Stub specifically — the Pass 2 stub-target policy (BR-ST3, BR-ST4, BR-ST5)."""
    return node is not None and node_status(node) == "stub"


def is_unauthored(node: Optional["NodeFile"]) -> bool:
    """Not yet written — stub or draft. **Deliberately not the same as `not participates`.**

    Story deferral (`_stub_tainted_story_ids`) asks a different question from
    participation, and collapsing the two would be a real bug. A story whose `scenes[]`
    contains an unwritten scene is deferred because its chain is incomplete — checking
    reachability through a scene nobody has authored yet would report findings about a
    gap the author already knows about.

    A story containing a *retired* scene is not incomplete. It is a finished story with a
    step that has been withdrawn, and its remaining scenes are live and must stay checked.
    Deferring it would silence real findings on live content, which is the failure mode
    this whole module exists to prevent — just pointed the other way.

    So: `deprecated` is excluded from participation and is **not** unauthored.
    """
    return node is not None and node_status(node) in ("stub", "draft")
