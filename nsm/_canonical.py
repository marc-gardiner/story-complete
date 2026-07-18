#!/usr/bin/env python3
# Copyright (c) 2026 Marc Gardiner. All rights reserved.
# SPDX-License-Identifier: LicenseRef-PolyForm-Internal-Use-1.0.0
# The engine is source-available for internal business use only.
# See LICENSE (engine) and docs/LICENSING.md (what each license covers).
"""
NSM — canonicalization and content hashing for ratification signatures.

One fingerprint, two consumers. A ratification signature (`ratified: { by, on, sha }`,
BR-S19) is a hash of a node's CONTENT taken at the moment a person signs it, and
BR-CT6 (Continuity staleness) is the same primitive at outcome-block scope. Both read
this module; neither restates the contract. The canonical form is FIXED PERMANENTLY —
changing anything here breaks every signature ever written, with a failure that gives
no hint why. Treat every line of `canonicalize` as load-bearing.

The contract (documented in meta.schema.yaml § ratification_semantics, translated
from Chronium's tools/lib/node-hash.mjs — the implementation this one replaces):

  - Editing the node's content must invalidate the signature; re-signing or a status
    flip must NOT. So two header fields are excluded from the hash:
      `ratified` — the signature block itself (a hash cannot include itself);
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
UNHASHED_HEADER_FIELDS = ("ratified", "status")

# The same fence the node parser recognises (_node_io._JSON_BLOCK_RE): the first
# ```json block in the file is the header, everything after its closing fence is
# the body. The two regexes must stay in agreement — a file the loader admits with
# one header must hash that same header.
_JSON_BLOCK_RE = re.compile(r"```json\s*\n(.*?)\n```", re.DOTALL)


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
    body = norm[:m.start()] + norm[m.end():]
    body = re.sub(r"[ \t]+\n", "\n", body)
    body = re.sub(r"\n+$", "\n", body)

    return _stable_json(stripped) + "\n BODY \n" + body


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

def outcome_canonicalize(raw: str) -> str:
    """The canonical string for a scene's conformance-relevant slice.

    Covers exactly what an eval_result's claim depends on: the structured
    outcome contract (`world_change`, key-sorted like the header) and the
    declared `pass_threshold`, plus the `## Expected Outcomes` prose section —
    the assertion list Continuity derives its checks from — normalized with the
    same whitespace rules as the node body. Everything else in the scene
    (setup prose, character state, connections) can change without invalidating
    a conformance claim, and therefore stays out of the hash.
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

    contract = {
        "world_change":   header.get("world_change"),
        "pass_threshold": header.get("pass_threshold"),
    }

    body = norm[m.end():]
    section = re.search(
        r"^##\s+Expected Outcomes\s*\n(.*?)(?=^##\s|\Z)", body,
        re.MULTILINE | re.DOTALL,
    )
    outcomes_prose = section.group(1) if section else ""
    outcomes_prose = re.sub(r"[ \t]+\n", "\n", outcomes_prose)
    outcomes_prose = re.sub(r"\n+$", "\n", outcomes_prose) if outcomes_prose else ""

    return _stable_json(contract) + "\n OUTCOMES \n" + outcomes_prose


def outcome_block_hash(raw: str) -> str:
    """The BR-CT6 fingerprint: sha256 of the outcome-scope canonical string, hex."""
    return hashlib.sha256(outcome_canonicalize(raw).encode("utf-8")).hexdigest()
