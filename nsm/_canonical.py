#!/usr/bin/env python3
# Copyright (c) 2026 Marc Gardiner. All rights reserved.
# SPDX-License-Identifier: LicenseRef-PolyForm-Internal-Use-1.0.0
# The engine is source-available for internal business use only.
# See LICENSE (engine) and docs/LICENSING.md (what each license covers).
"""
NSM — canonicalization and content hashing for ratification signatures.

One fingerprint, two consumers. A ratification signature (`ratified: { by, on, sha }`,
BR-S19) is a hash of a node's CONTENT taken at the moment a person signs it, and
BR-CT6 (Continuity staleness) is the same primitive at outcome-block scope
(`expected_outcomes` + `world_change` + `pass_threshold`). Both read this module;
neither restates the contract. The canonical form is FIXED PERMANENTLY — changing
anything here breaks every signature ever written, with a failure that gives no hint
why. Treat every line of `canonicalize` as load-bearing.

The contract (documented in meta.schema.yaml § ratification_semantics, translated
from Chronium's tools/lib/node-hash.mjs — the implementation this one replaces):

  - Editing the node's content must invalidate the signature; re-signing or a status
    flip must NOT. So three header fields are excluded from the hash:
      `ratified` — the signature block itself (a hash cannot include itself);
      `sealed`   — the same reason, for the self-hash an eval_result carries to make
                   BR-S21 immutability checkable (schema v1.16);
      `status`   — authoring completeness is orthogonal to approval, and in repos
                   that couple the two (Chronium's campaign) the flip IS the act of
                   signing; hashing it would make every signature self-invalidating.
  - The header is parsed and re-serialized deterministically (keys sorted
    recursively, 2-space indent, non-ASCII unescaped), so insignificant JSON
    re-formatting — key order, spacing — never rots a signature.
  - The body is hashed near-verbatim: CRLF -> LF (git autocrlf on Windows),
    trailing whitespace stripped per line, trailing newlines collapsed to exactly
    one. No Unicode normalization, no reflowing: the bytes the human read are the
    bytes the hash covers.
"""

import hashlib
import json
import re

# Fields excluded from the content hash. See module docstring. Fixed permanently.
#
# `sealed` joined this list in schema v1.16 for exactly the reason `ratified` is on it:
# it carries a hash of the node it sits in, and a hash cannot include itself. Adding it
# is NOT a canonicalization change in the sense ADR 0006 forbids — the exclusion is a
# dict filter, so filtering a key that no existing node carries is a no-op and every
# signature written before v1.16 still verifies. Verified against the corpus at the time:
# no node header declared `sealed`.
UNHASHED_HEADER_FIELDS = ("ratified", "sealed", "status")

# The same fence the node parser recognises (_node_io._JSON_BLOCK_RE): the first
# ```json block in the file is the header, everything after its closing fence is
# the body. The two regexes must stay in agreement — a file the loader admits with
# one header must hash that same header.
_JSON_BLOCK_RE = re.compile(r"```json\s*\n(.*?)\n```", re.DOTALL)


# Trailing spaces/tabs at the end of any line, including a final line with no newline.
_TRAILING_WS = re.compile(r"[ \t]+(?=\n|\Z)")


class CanonicalizationError(ValueError):
    """The file cannot be canonicalized — no parseable ```json header (BR-S18)."""


def _stable_json(header: dict) -> str:
    # Deterministic JSON: keys sorted recursively, 2-space indent, non-ASCII
    # unescaped. This is the Python spelling of Chronium's stableStringify
    # (JSON.stringify(sortKeys(v), null, 2)); numbers render as json.dumps renders
    # them, which is part of the fixed contract.
    return json.dumps(header, sort_keys=True, indent=2, ensure_ascii=False)


def canonicalize(raw: str) -> str:
    """The canonical string that gets hashed. Raises CanonicalizationError if the
    file has no parseable ```json header — a node that fails BR-S18 has no
    trustworthy content to sign."""
    norm = raw.replace("\r\n", "\n")
    m = _JSON_BLOCK_RE.search(norm)
    if not m:
        raise CanonicalizationError("node has no ```json header block")
    try:
        header = json.loads(m.group(1))
    except json.JSONDecodeError as exc:
        raise CanonicalizationError(f"JSON header does not parse: {exc}") from exc
    if not isinstance(header, dict):
        raise CanonicalizationError(
            f"JSON header is a {type(header).__name__}, expected an object"
        )

    stripped = {k: v for k, v in header.items() if k not in UNHASHED_HEADER_FIELDS}

    # The body is everything that is not the header fence — including any text
    # BEFORE the fence. Chronium anchored its fence at byte 0 so a preamble could
    # not exist; the engine's parser accepts one, and a hash that ignored it would
    # let an edit land in front of a signed header without rotting the signature.
    #
    # The two regions are kept apart. They used to be concatenated with nothing between
    # them, so the fence boundary was not in the hash and a line moved from above the
    # header to below it left the signature valid (BUG-A14) -- the very edit the
    # paragraph above says must rot it. A node with no preamble (every Chronium node,
    # and every signed node in this repo) hashes exactly as before: the preamble is
    # only represented when there is one. See ADR 0006 section "Second correction".
    #
    # Trailing whitespace is stripped from EVERY line, the last one included. The
    # pattern was `[ \t]+\n`, which only sees a line that ends in a newline: a body
    # ending `text   ` kept its spaces until an editor added the final newline and then
    # lost them, so adding a newline changed the hash (BUG-D10) -- BUG-14's false-stale
    # surviving in one corner. Third correction in ADR 0006; no node's hash moves.
    preamble = _TRAILING_WS.sub("", norm[:m.start()])
    body = _TRAILING_WS.sub("", norm[m.end():])
    # Exactly one trailing newline — including the zero case. This was
    # `re.sub(r"\n+$", "\n", body)`, which collapses one-or-more and leaves a body with
    # NONE untouched: hash(body) != hash(body + "\n") while hash(body + "\n") ==
    # hash(body + "\n\n"). A node signed without a final newline then reported BR-S19
    # stale the moment an end-of-file-fixer hook, an editor-on-save, or git added one —
    # a signature invalidated by a change that alters no content, which is the one
    # distinction this whole mechanism exists to make (BUG-14).
    #
    # The stated rule never changed; this makes the code match it, which is the only
    # correction ADR 0006 permits. Verified before changing: 952 hashable nodes in this
    # repo, zero hash changes, zero signatures affected. See ADR 0006 § One correction.
    body = body.rstrip("\n") + "\n"

    if not preamble:
        return _stable_json(stripped) + "\n BODY \n" + body
    # Length-prefixed, so no body text can imitate the boundary.
    return (_stable_json(stripped) + f"\n PREAMBLE {len(preamble)} \n" + preamble
            + "\n BODY \n" + body)


def content_hash(raw: str) -> str:
    """The content hash: sha256 of the canonical string, hex."""
    return hashlib.sha256(canonicalize(raw).encode("utf-8")).hexdigest()


# ─── The second consumer: Continuity staleness (BR-CT6) ──────────────────────
#
# Same primitive, different scope. BR-S19 hashes a whole node when a human
# approves it; BR-CT6 hashes a scene's conformance-relevant slice when an eval
# runs, so a later spec edit makes the eval_result's claim visibly stale
# ("conformance unknown", ARCHITECTURE.md § staleness). Defining the scope here,
# beside content_hash, is what keeps "one fingerprint, two consumers" true —
# an eval-writer that invented its own hash would be a second scheme to
# reconcile forever.
#
# NOT YET LOAD-BEARING: no eval_result records this hash until Continuity's
# eval-writer lands. It becomes as permanent as canonicalize() the moment the
# first eval_result embeds one — change it before that, never after.
#
# Re-pointed 2026-07-18 (schema v1.15) off the `## Expected Outcomes` prose and
# onto the header array, under exactly that rule: the eval-writer is two steps
# away, no eval_result exists in any universe, so nothing recorded moves. This
# was the last moment the scope could be corrected. It is now closed.
# Contract: meta.schema.yaml § ratification_semantics.outcome_block_canonicalization.

# Fields covered by the outcome-block hash. See OUTCOME_BLOCK_FIELDS' three-line
# justification below; fixed permanently from the first eval_result written.
OUTCOME_BLOCK_FIELDS = ("expected_outcomes", "world_change", "pass_threshold")


def outcome_canonicalize(raw: str) -> str:
    """The canonical string for a scene's conformance-relevant slice.

    Covers exactly what an eval_result's claim depends on, all from the header:
    `expected_outcomes` (the assertion list Layer 3 matches against by stable ID),
    `world_change` (the outcome contract), and the declared `pass_threshold`.
    Key-sorted by the same `_stable_json` the node hash uses, so insignificant
    JSON re-formatting never rots a recorded hash.

    **No prose.** This scope originally covered the `## Expected Outcomes` prose
    section, written when prose was the only place outcomes lived; schema v1.13
    moved the machine-readable outcomes into `expected_outcomes[]`, and that array
    — not the prose — is what Layer 3 reads. The prose is the human mirror of it.
    Hashing the mirror would report stale on a reworded bullet and stay silent on
    an `assertion_expression` that changed underneath the claim, and a staleness
    signal that fires on cosmetic edits is one authors learn to ignore (BR-G14).

    The consequence is accepted deliberately: on a prose-only scene, editing the
    outcomes prose no longer invalidates the eval. Such a scene has no stable
    outcome IDs, so Layer 3 cannot run on it and its conformance state is already
    *unknown* — there is no claim there to invalidate.

    The **whole** `expected_outcomes` array is covered, not a chosen subset. The
    two errors are not symmetric under permanence: hashing too much causes a false
    *stale* (an unnecessary re-run), hashing too little causes a false *valid* (a
    conformance claim silently wrong about the current spec). Prefer the
    conservative error, and prefer a rule statable in one sentence — a rule nobody
    can restate is one that gets re-derived differently later.
    """
    norm = raw.replace("\r\n", "\n")
    m = _JSON_BLOCK_RE.search(norm)
    if not m:
        raise CanonicalizationError("node has no ```json header block")
    try:
        header = json.loads(m.group(1))
    except json.JSONDecodeError as exc:
        raise CanonicalizationError(f"JSON header does not parse: {exc}") from exc
    if not isinstance(header, dict):
        raise CanonicalizationError(
            f"JSON header is a {type(header).__name__}, expected an object"
        )

    # An absent field hashes as null rather than being omitted: a scene that drops
    # `pass_threshold` must not collide with one that never had it.
    contract = {field: header.get(field) for field in OUTCOME_BLOCK_FIELDS}

    return _stable_json(contract)


def outcome_block_hash(raw: str) -> str:
    """The BR-CT6 fingerprint: sha256 of the outcome-scope canonical string, hex."""
    return hashlib.sha256(outcome_canonicalize(raw).encode("utf-8")).hexdigest()
