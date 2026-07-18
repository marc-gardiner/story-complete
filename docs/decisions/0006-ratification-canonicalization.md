# ADR 0006 — The ratification canonicalization is permanent

**Status:** permanent · **Enforced by:** BR-S19 (BR-CT6 pending) · **Shipped:** v0.5.0 (schema v1.12) · **Code:** `nsm/_canonical.py`

## Decision

`ratified: { by, on, sha }` records a human approval on a node. The `sha` is
sha256 over a canonical form fixed permanently: the JSON header parsed and
re-serialized deterministically (keys sorted recursively, 2-space indent,
non-ASCII unescaped) with **`ratified` and `status` excluded**, joined to the
body normalized only for CRLF→LF, per-line trailing whitespace, and trailing
newlines. No Unicode normalization — the bytes the human read are the bytes the
hash covers. Translated from Chronium's proven `node-hash.mjs`, with one
divergence: text before the header fence is hashed too (the engine's parser
accepts a preamble; ignoring it would let an edit land in front of a signed
header without rotting the signature).

`ratified` is **orthogonal to `status`**. An unsigned node is a fact, not a
defect; the only thing that blocks is a signature whose hash no longer matches
the node it sits on. "Nothing merges unless signed" is consuming-repo CI policy,
not an engine rule (the same split BR-T4 makes for telemetry coverage).

## Why

Changing the canonicalization later breaks every signature ever written, with a
failure that gives no hint why — so it is a design decision, not a detail of the
check. Excluding `status` keeps approval orthogonal to authoring completeness
(and keeps Chronium's campaign, where the status flip *is* the act of signing,
from self-invalidating). One implementation is shared by the signer
(`nsm-ratify`) and the checker (Pass 1), so record and check cannot drift.

## Known limit

The hash is a convention, not cryptography — an agent told to sign nodes will
sign them. It catches content edited after approval, the real and recurring
failure; git authorship remains the audit trail for who was involved.

## One fingerprint, two consumers

BR-CT6 (Continuity staleness) is the same primitive at outcome-block scope:
`outcome_block_hash` covers `world_change` + `pass_threshold` + the
`## Expected Outcomes` section. Defined beside `content_hash` so no eval-writer
invents a second scheme. **Not yet load-bearing** — it becomes as permanent as
the node hash the moment the first `eval_result` embeds one, never after.
