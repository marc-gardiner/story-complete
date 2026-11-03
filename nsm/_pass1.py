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

import re

from ._canonical import CanonicalizationError, content_hash
from ._node_io import Issue, NodeFile
from ._common import (
    TYPE_PREFIXES,
    _get_pass1_required,
    _get_pass1_warn_required,
    CONNECTION_NON_GRAPH_KEYS,
    _infer_type_from_filename,
    _load_genre_profiles,
    _load_enum_enforcement,
    _get_enum_values,
    _resolve_enum_targets,
    _load_valid_connection_types,
)


def _p1_check_parse_error(node: NodeFile, issues: list[Issue]) -> bool:
    """1z. A node-named file whose header cannot be read is a blocking failure (BR-S18).

    Returns True when the node is broken, so the caller skips every other check: they
    all read the header, and there isn't one. The issue is keyed by filename because a
    broken node has no id — which is the whole problem with it. Rationale: ADR 0002
    (docs/decisions/0002-absence-is-not-approval.md).
    """
    if not node.parse_error:
        return False
    issues.append(Issue(
        node_id=node.filename, pass_num=1, field="header", severity="block",
        reason=(
            f"{node.parse_error}; the filename declares this a "
            f"{_infer_type_from_filename(node.filename)} node, so it cannot be "
            f"skipped (BR-S18)"
        ),
        rule_id="schema.unparseable-node-header",
    ))
    return True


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


def _p1_check_duplicate_id(node: NodeFile, issues: list[Issue]) -> None:
    """1a'. Node IDs are unique within a universe (BR-S22).

    The loader marks a file whose id an earlier file already claimed, and keeps it under
    its path so neither file vanishes. Blocking is the only honest answer: two files
    claiming one identity is not a state any later pass can reason about, and picking
    one on the author's behalf is how the other went missing (BUG-A05). The same guard
    already existed for outcome IDs (BR-S20) and manifest test_ids; the graph's own
    primary key was the one without it.
    """
    if not node.duplicate_of:
        return
    first, this = node.duplicate_of
    issues.append(Issue(
        node_id=node.node_id, pass_num=1, field="id", severity="block",
        reason=(
            f"id '{node.node_id}' is declared by two files: {first} and {this} — the "
            f"id is the graph's primary key, so one would silently replace the other; "
            f"give each file its own id (BR-S22)"
        ),
        rule_id="schema.duplicate-node-id",
    ))


def _p1_check_declared_enums(node_id: str, ntype: str, h: dict, issues: list[Issue]) -> None:
    """1b/1f/1h/1i/1j. Every field with a declared vocabulary is checked (BR-S17).

    Driven by meta.schema.yaml § enum_enforcement rather than by one helper per field.
    This is the closure property: a vocabulary declared in the schema is enforced because
    it is in the table, not because someone remembered to write a check for it. Before
    this existed, prominence, world_change[].outcome_type and story_type each declared a
    vocabulary that nothing validated — and the checks that consume those fields skip
    values they do not recognise, so the universe reported clean while the field silently
    disabled the very check it was meant to feed.
    """
    for entry in _load_enum_enforcement():
        node_types = entry.get("node_types") or []
        if "*" not in node_types and ntype not in node_types:
            continue

        valid = _get_enum_values(entry.get("enum", ""))
        if not valid:
            continue  # registry unreadable — skip rather than fail every node

        for label, value in _resolve_enum_targets(entry.get("field", ""), h):
            if value in valid:
                continue
            if entry.get("message") == "registry":
                registry = entry.get("registry_file", "the type registry")
                reason = (
                    f"{label} value '{value}' is not registered in {registry}; "
                    f"valid types: {sorted(valid)}"
                )
            else:
                reason = (
                    f"{label} value '{value}' is not in the allowed set: {sorted(valid)}"
                )
            issues.append(Issue(
                node_id=node_id, pass_num=1, field=label,
                severity=entry.get("severity", "block"), reason=reason,
            ))


def _p1_check_status(node_id: str, h: dict, issues: list[Issue]) -> None:
    """1c. Stub status emits a warn. The status enum itself is checked by BR-S17."""
    status = h.get("status")
    if status == "stub":
        issues.append(Issue(
            node_id=node_id, pass_num=1, field="status", severity="warn",
            reason=f"node {node_id} has status: stub — content not yet authored",
        ))


def _p1_check_pass_threshold(node_id: str, h: dict, issues: list[Issue]) -> None:
    """1d. pass_threshold must be a float in [0.0, 1.0] if present.

    "Absent" and "present but null" are not the same shape here (BUG-C01): unlike a
    reference field, where null and absent both mean "nothing to check", a declared
    `pass_threshold: null` is a broken required-shaped numeric field, and downstream
    consumers (tools/continuity_plan.py, tools/continuity_check.py) read the key with
    a default that only applies when it is absent — `header.get("pass_threshold",
    1.0)` returns None, not 1.0, when the key is present and null, and crashes
    comparing `rate < None`. Block it here instead of letting it reach Continuity.
    """
    if "pass_threshold" not in h:
        return
    pt = h["pass_threshold"]
    if pt is None:
        issues.append(Issue(
            node_id=node_id, pass_num=1, field="pass_threshold", severity="block",
            reason="pass_threshold: null is not a valid shape — omit the field "
                   "entirely if no threshold applies, or declare a float in "
                   "[0.0, 1.0]",
        ))
        return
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
    """1e. Required fields per node type must be present and non-empty (BR-S1).

    "Absent" and "present but empty" are different author mistakes, so they get
    different wording. Testing the key alone let `"location": null` through: Pass 2 then
    skipped the falsy ref and the scene dropped out of every coverage check (BUG-A06).
    Only null, "" and whitespace count as empty — an empty list/object is left alone,
    because some required list fields may legitimately be empty on a stub.
    """
    for rf in _get_pass1_required().get(ntype, []):
        if rf not in h:
            issues.append(Issue(
                node_id=node_id, pass_num=1, field=rf, severity="block",
                reason=f"required field '{rf}' is absent from JSON header",
            ))
        elif h[rf] is None or (isinstance(h[rf], str) and not h[rf].strip()):
            issues.append(Issue(
                node_id=node_id, pass_num=1, field=rf, severity="block",
                reason=(
                    f"required field '{rf}' is present but empty ({h[rf]!r}); "
                    f"a required field needs a concrete value"
                ),
            ))


def _p1_check_warn_fields(node_id: str, ntype: str, h: dict, issues: list[Issue]) -> None:
    """1e-warn. Warning-severity required fields per node type (BR-S14)."""
    for rf in _get_pass1_warn_required().get(ntype, []):
        if rf not in h:
            issues.append(Issue(
                node_id=node_id, pass_num=1, field=rf, severity="warn",
                reason=f"recommended field '{rf}' is absent from JSON header",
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


def _p1_check_outcome_ids(node_id: str, h: dict, issues: list[Issue]) -> None:
    """1m. expected_outcomes[].id must be well-formed and unique within the scene (BR-S20).

    The stable outcome ID is the join key every Continuity conformance capability reads —
    the requirements export keys on it, the ledger records coverage against it, --diff
    diffs it. A malformed or colliding key makes the join silently wrong, so it blocks at
    Pass 1 rather than corrupting a coverage computation downstream. The rule fires only
    where the optional expected_outcomes field is present: a prose-only scene is
    un-migrated, not invalid, and is reported conformance unknown rather than blocked.

    Well-formed means `{scene-id}/o{n}` with n a positive integer (no leading zero). The
    suffix is NOT required to equal list position — the ID is stamped once by the
    backfill and is stable thereafter, so gaps (o1, o2, o5) are legal.
    """
    outcomes = h.get("expected_outcomes")
    if not isinstance(outcomes, list):
        return
    id_pattern = re.compile(rf"{re.escape(node_id)}/o[1-9][0-9]*")
    seen: set[str] = set()
    for i, entry in enumerate(outcomes):
        if not isinstance(entry, dict):
            issues.append(Issue(
                node_id=node_id, pass_num=1, field=f"expected_outcomes[{i}]", severity="block",
                reason=(
                    f"expected_outcomes[{i}] must be an object carrying a stable id of the "
                    f"form {node_id}/o{{n}} (BR-S20)"
                ),
                rule_id="schema.outcome-id-wellformed",
            ))
            continue
        oid = entry.get("id")
        if not isinstance(oid, str) or not oid:
            issues.append(Issue(
                node_id=node_id, pass_num=1, field=f"expected_outcomes[{i}].id", severity="block",
                reason=(
                    f"expected_outcomes[{i}].id is missing — every outcome needs a stable "
                    f"id of the form {node_id}/o{{n}} (BR-S20)"
                ),
                rule_id="schema.outcome-id-wellformed",
            ))
            continue
        if not id_pattern.fullmatch(oid):
            issues.append(Issue(
                node_id=node_id, pass_num=1, field=f"expected_outcomes[{i}].id", severity="block",
                reason=(
                    f"expected_outcomes[{i}].id '{oid}' is not of the form "
                    f"{node_id}/o{{n}} (n a positive integer) (BR-S20)"
                ),
                rule_id="schema.outcome-id-wellformed",
            ))
            continue
        if oid in seen:
            issues.append(Issue(
                node_id=node_id, pass_num=1, field=f"expected_outcomes[{i}].id", severity="block",
                reason=(
                    f"expected_outcomes[{i}].id '{oid}' duplicates an earlier outcome id "
                    f"in this scene (BR-S20)"
                ),
                rule_id="schema.outcome-id-wellformed",
            ))
            continue
        seen.add(oid)


def _p1_check_connection_keys(node_id: str, h: dict, issues: list[Issue]) -> None:
    """1j. Every connections block key must be a registered type or known field."""
    conns = h.get("connections") or {}
    if not isinstance(conns, dict):
        return  # shape violation — _p1_check_reference_shapes (BR-S23) already blocks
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


def _p1_check_sealed(node: NodeFile, issues: list[Issue]) -> None:
    """1m. A sealed eval_result must still match what was written (BR-S21).

    An eval_result is evidence, not a design artefact: it records what a run observed,
    and a new run writes a new node. `sealed: { on, sha }` is the node's own content
    hash at write time, so an edit after the fact is catchable rather than merely
    forbidden in prose — the self-model claimed immutability long before anything
    enforced it.

    Deliberately narrow, exactly as BR-S19 is: an *unsealed* eval_result is unsealed,
    which is a fact rather than a defect, and a repo wanting every run record sealed has
    a CI policy, not an engine rule. What blocks is the one false claim available — a
    node asserting "this is the run record as written" when it is not.

    Reuses `content_hash` with `sealed` excluded (schema v1.16), the same way `ratified`
    is excluded: a hash cannot include itself. One primitive, three consumers.
    """
    block = node.header.get("sealed")
    if block is None:
        return
    if not isinstance(block, dict) or not block.get("sha"):
        issues.append(Issue(
            node_id=node.node_id, pass_num=1, field="sealed", severity="block",
            reason=(
                "sealed block carries no verifiable sha — an immutability claim that "
                "cannot be checked asserts nothing; re-write the run record or remove "
                "the block (BR-S21)"
            ),
            rule_id="schema.mutated-eval-result",
        ))
        return
    try:
        actual = content_hash(node.path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, CanonicalizationError) as exc:
        issues.append(Issue(
            node_id=node.node_id, pass_num=1, field="sealed.sha", severity="block",
            reason=f"sealed.sha cannot be verified — node content unreadable: {exc} (BR-S21)",
            rule_id="schema.mutated-eval-result",
        ))
        return
    if actual != block["sha"]:
        issues.append(Issue(
            node_id=node.node_id, pass_num=1, field="sealed.sha", severity="block",
            reason=(
                "sealed.sha does not match the node's current content hash — the run "
                "record was edited after it was written (BR-S21)"
            ),
            rule_id="schema.mutated-eval-result",
        ))


# Ratification is DISABLED (decided 2026-09-24, schema v1.20; BR-S19 DISABLED in the
# catalogue). Source control already records who authorised a change and what changed,
# and a reviewed pull request is the approval — the per-node signature was turning every
# edit to a signed node into a re-sign chore for a guarantee review already gives.
# Switched off, not removed: _p1_check_ratified and the coverage inform below are kept
# intact so re-enabling is this one line. Re-enabling is a decision, not a fix. Its one
# known precondition, BUG-A14 (text moved across the header fence left the hash
# unchanged), was fixed 2026-10-03 -- ADR 0006 section "Second correction". nsm-ratify reads this flag to tell its user the signature is not checked.
RATIFICATION_ENABLED = False


def _p1_report_unverified_signatures(nodes: dict[str, NodeFile], carrying: int,
                                     issues: list[Issue]) -> None:
    """While ratification is disabled: say that signatures are present and unchecked.

    A `ratified` block is still accepted, so a file can go on asserting "a human approved
    this content" long after the content moved. Accepting that silently is the
    accepted-but-not-enforced input ADR 0002 names — a signature nothing checks must not
    read as an approval something checked. One inform on the universe node, like the
    coverage inform it replaces; nothing at all when no node carries a block.
    """
    if carrying == 0:
        return
    universe = next((n for n in nodes.values() if n.node_type == "universe"), None)
    if universe is None:
        return
    total = sum(1 for n in nodes.values() if not n.parse_error)
    issues.append(Issue(
        node_id=universe.node_id, pass_num=1, field="ratified", severity="inform",
        reason=(
            f"{carrying} of {total} nodes carry a ratified block — ratification is "
            f"disabled, so none of these signatures is verified (BR-S19 DISABLED)"
        ),
        rule_id="schema.ratification-disabled",
    ))


def _p1_check_ratified(node: NodeFile, issues: list[Issue]) -> bool:
    """1l. A ratified block must still match the node it signs (BR-S19).

    Returns True when the node carries a VALID signature, so the caller can report
    coverage. The rule is deliberately narrower than the gap it addresses: an absent
    block is not a finding — unsigned is a fact, not a defect, and "nothing merges
    unless signed" is the consuming repo's CI policy, not an engine rule. The only
    thing that blocks is the one false claim in the model: a signature that no longer
    matches the node it sits on, meaning the node was edited after it was signed.

    The hash is recomputed from the file with the same canonicalization the signer
    (nsm-ratify) used — _canonical.content_hash, ratified and status excluded — so the
    check and the record cannot drift apart by construction.
    """
    block = node.header.get("ratified")
    if block is None:
        return False
    if not isinstance(block, dict) or not block.get("sha"):
        # A signature that cannot be verified asserts nothing checkable. Treating it
        # as valid would let a malformed block stand in for approval forever; treating
        # it as absent would silently drop a record someone wrote. It blocks.
        issues.append(Issue(
            node_id=node.node_id, pass_num=1, field="ratified", severity="block",
            reason=(
                "ratified block carries no verifiable sha — a signature that cannot "
                "be verified asserts nothing checkable; re-sign the node with "
                "nsm-ratify or remove the block (BR-S19)"
            ),
            rule_id="schema.stale-ratification-signature",
        ))
        return False
    try:
        actual = content_hash(node.path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, CanonicalizationError) as exc:
        # The loader already admitted this node, so this is a race or an unreadable
        # disk, not a normal path. A signature that cannot be checked must not pass.
        issues.append(Issue(
            node_id=node.node_id, pass_num=1, field="ratified.sha", severity="block",
            reason=f"ratified.sha cannot be verified — node content unreadable: {exc} (BR-S19)",
            rule_id="schema.stale-ratification-signature",
        ))
        return False
    if actual != block["sha"]:
        issues.append(Issue(
            node_id=node.node_id, pass_num=1, field="ratified.sha", severity="block",
            reason=(
                "ratified.sha does not match the node's current content hash — the "
                "node was edited after it was signed (BR-S19)"
            ),
            rule_id="schema.stale-ratification-signature",
        ))
        return False
    return True


def _p1_report_signature_coverage(nodes: dict[str, NodeFile], signed: int,
                                  issues: list[Issue]) -> None:
    """Signature coverage inform: N of M nodes signed.

    Emitted only when at least one node carries a valid signature — adoption is
    additive, and a universe that has not opted into signing must stay untouched
    (no new output, no golden-fixture churn). Attached to the universe node because
    coverage is a universe-level fact; a node set with no universe node (some
    fixtures) has no place to report it and gets none. The engine reports the
    number; whether the number is acceptable is the consuming repo's policy — the
    same split BR-T4 makes for telemetry coverage.
    """
    if signed == 0:
        return
    universe = next((n for n in nodes.values() if n.node_type == "universe"), None)
    if universe is None:
        return
    total = sum(1 for n in nodes.values() if not n.parse_error)
    issues.append(Issue(
        node_id=universe.node_id, pass_num=1, field="ratified", severity="inform",
        reason=f"signature coverage: {signed} of {total} nodes signed",
        rule_id="schema.ratification-coverage",
    ))


# ─── The Pass 1 check registry ───────────────────────────────────────────────
#
# One row per per-node check: (name, fixtures that exercise it, node_types or
# None for all, invoke). run_pass1 iterates this table for every node — the
# table IS the pass. tests/test_check_registry.py fails if a row names a
# fixture that does not exist. Two checks stay outside the table because they
# are not per-node rows: the BR-S18 parse-error short-circuit (it decides
# whether the table runs at all) and BR-S19 (its per-node result feeds the
# universe-level coverage inform).

def _p1_check_reference_shapes(node_id: str, ntype: str, h: dict, issues: list[Issue]) -> None:
    """1l. Reference-valued header fields hold the shape later passes read them with (BR-S23).

    Passes 2-4 use these values as dictionary keys, so a list or object there ended the run
    in a TypeError. Type only: whether the ID resolves stays Pass 2's job, and null counts
    as absent (null and empty bindings are BUG-A06 / BUG-A07).
    """
    def _bad(field: str, reason: str) -> None:
        issues.append(Issue(node_id=node_id, pass_num=1, field=field, severity="block",
                            reason=f"{reason} (BR-S23)"))

    if ntype == "scene":
        for fld in ("primary_character", "location", "object"):
            ref = h.get(fld)
            if ref is not None and not isinstance(ref, str):
                _bad(fld, f"{fld} must be a single node ID string, got {type(ref).__name__}")
        secondary = h.get("secondary_characters")
        if secondary is not None and not isinstance(secondary, list):
            # Checked unconditionally, not only "if it happens to already be a
            # list" (BUG-C08): a bare string used to skip this check entirely,
            # and Pass 2 then iterated it character by character (Python iterates
            # a string), producing one bogus "does not exist" finding per letter
            # instead of a single shape violation.
            _bad("secondary_characters",
                 f"secondary_characters must be a list, got {type(secondary).__name__}")
        elif isinstance(secondary, list):
            for ref in secondary:
                if ref is not None and not isinstance(ref, str):
                    _bad("secondary_characters",
                         f"secondary_characters entries must be node ID strings, got {type(ref).__name__}")
                    break
    elif ntype == "story":
        # _p2_check_story_refs indexes `nodes` with the raw `character` value the
        # same unguarded way the scene fields above were fixed for.
        ref = h.get("character")
        if ref is not None and not isinstance(ref, str):
            _bad("character", f"character must be a single node ID string, got {type(ref).__name__}")
    elif ntype == "eval_result":
        # _p2_check_eval_result_refs indexes `nodes` with the raw `scene_id` value
        # the same unguarded way the scene fields above were fixed for.
        ref = h.get("scene_id")
        if ref is not None and not isinstance(ref, str):
            _bad("scene_id", f"scene_id must be a single node ID string, got {type(ref).__name__}")

    # Every node type: `connections` must be an object. _p2_check_connection_refs
    # calls `.get()` on whatever it got with no shape check upstream, so a list or
    # other non-dict crashed Pass 2 with AttributeError instead of a finding.
    conns = h.get("connections")
    if conns is not None and not isinstance(conns, dict):
        _bad("connections", f"connections must be an object, got {type(conns).__name__}")

    crefs = h.get("context_refs")
    if crefs is None:
        return
    if not isinstance(crefs, dict):
        _bad("context_refs",
             f"context_refs must be an object mapping an alias to a node ID string, got {type(crefs).__name__}")
    elif any(not isinstance(v, str) for v in crefs.values()):
        _bad("context_refs", "context_refs values must be node ID strings")


def _p1_check_precondition_outcomes(node_id: str, h: dict, issues: list[Issue],
                                    fld: str = "preconditions") -> None:
    """1m. A typed precondition must name its outcome (BR-S24).

    `_is_typed_precondition` is true on the presence of the `outcome` key, so
    `{"source": ..., "outcome": null}` was typed — and every later check compared the
    source's outcomes against None and found nothing wrong (BUG-33). The key does not
    satisfy the field; the value has to.

    `fld` is `preconditions` on a scene and `entry_conditions` on a story: a story's
    typed entry condition is the same claim at the story's door (BUG-D05, BR-I23).
    """
    preconditions = h.get(fld)
    if not isinstance(preconditions, list):
        return
    for i, p in enumerate(preconditions):
        if not (isinstance(p, dict) and "outcome" in p):
            continue
        outcome = p["outcome"]
        if isinstance(outcome, str) and outcome.strip():
            continue
        issues.append(Issue(
            node_id=node_id, pass_num=1, field=f"{fld}[{i}].outcome",
            severity="block",
            reason=(
                f"{fld}[{i}] declares an outcome key but it is "
                f"{'empty' if outcome is None or isinstance(outcome, str) else type(outcome).__name__}"
                f" — a typed precondition must name the outcome it needs from "
                f"{p.get('source', 'its source')} (BR-S24)"
            ),
        ))


PASS1_CHECKS: tuple[tuple[str, tuple[str, ...], object, object], ...] = (
    ("id-prefix", ("test.schema-wrong-id-prefix",), None,
     lambda n, i: _p1_check_id_prefix(n.node_id, n.filename, i)),
    ("duplicate-id", ("test.duplicate-node-id",), None,
     lambda n, i: _p1_check_duplicate_id(n, i)),
    ("declared-enums",
     ("test.declared-enum-vocabulary", "test.schema-unknown-status",
      "test.rule-invalid-enum", "test.schema-scene-type-invalid",
      "test.coverage-role-invalid-value", "test.universe-role-invalid"), None,
     lambda n, i: _p1_check_declared_enums(n.node_id, n.node_type, n.header, i)),
    ("status-stub", ("test.stub-in-draft-scenes",), None,
     lambda n, i: _p1_check_status(n.node_id, n.header, i)),
    ("pass-threshold", ("test.scene-invalid-pass-threshold",), None,
     lambda n, i: _p1_check_pass_threshold(n.node_id, n.header, i)),
    ("required-fields", ("test.schema-missing-required-field",
                         "test.story-missing-required-fields"), None,
     lambda n, i: _p1_check_required_fields(n.node_id, n.node_type, n.header, i)),
    ("warn-fields", ("test.character-missing-required-fields",), None,
     lambda n, i: _p1_check_warn_fields(n.node_id, n.node_type, n.header, i)),
    ("connection-keys", ("test.schema-unknown-connection",), None,
     lambda n, i: _p1_check_connection_keys(n.node_id, n.header, i)),
    # BR-S19 is invoked by name in run_pass1 rather than through this lambda
    # column: its per-node boolean feeds the universe-level coverage inform,
    # which no other check has. The row keeps its position (emission order is
    # load-bearing) and its fixture wiring. While RATIFICATION_ENABLED is False
    # the row only counts ratified blocks for the not-verified inform.
    ("ratified", ("test.stale-ratification-signature",), None, None),
    ("sealed", ("test.eval-result-mutated",), ("eval_result",),
     lambda n, i: _p1_check_sealed(n, i)),
    ("character-gate", ("test.character-gate-id-ref",), ("scene",),
     lambda n, i: _p1_check_character_gate(n.node_id, n.header, i)),
    ("outcome-ids", ("test.outcome-id-wellformed", "test.outcome-id-duplicate"), ("scene",),
     lambda n, i: _p1_check_outcome_ids(n.node_id, n.header, i)),
    ("universe-genre", ("test.universe-invalid-genre",), ("universe",),
     lambda n, i: _p1_check_universe_genre(n.node_id, n.header, i)),
    ("reference-shapes", ("test.reference-shape-invalid",), None,
     lambda n, i: _p1_check_reference_shapes(n.node_id, n.node_type, n.header, i)),
    ("precondition-outcomes", ("test.precondition-empty-outcome",), ("scene", "story"),
     lambda n, i: _p1_check_precondition_outcomes(
         n.node_id, n.header, i,
         "entry_conditions" if n.node_type == "story" else "preconditions")),
)


def run_pass1(nodes: dict[str, NodeFile]) -> list[Issue]:
    issues: list[Issue] = []
    signed = 0
    carrying = 0

    for node in nodes.values():
        # Must come first and short-circuit: every check below reads the header, and a
        # broken node does not have one (BR-S18).
        if _p1_check_parse_error(node, issues):
            continue

        for _name, _fixtures, node_types, invoke in PASS1_CHECKS:
            if node_types is not None and node.node_type not in node_types:
                continue
            if _name == "ratified":
                if not RATIFICATION_ENABLED:
                    carrying += node.header.get("ratified") is not None
                elif _p1_check_ratified(node, issues):
                    signed += 1
                continue
            invoke(node, issues)

    if RATIFICATION_ENABLED:
        _p1_report_signature_coverage(nodes, signed, issues)
    else:
        _p1_report_unverified_signatures(nodes, carrying, issues)
    return issues
