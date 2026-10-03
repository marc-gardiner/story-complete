```json
{
  "id": "object.ratification-signer",
  "type": "object",
  "version": "1.1",
  "status": "deprecated",
  "owned_by": "story-complete-team",
  "outcomes": {
    "node-signed": "the engine records a human approval decision on a node as a ratified block — { by, on, sha } — where sha is a content hash of the node taken at signing time, computed with the ratified block and the status field excluded; re-signing or a status flip never invalidates a signature, a content edit always does",
    "signature-revoked": "an existing ratified block is removed from a node on request (--unsign); the node returns to the unsigned state, which is a fact and not a defect",
    "stale-signature-detected": "a ratified block whose sha no longer matches the node's current content hash is identified by name — the file asserts a human approved this content, and this is not the content they approved"
  },
  "exposes": ["node-signed", "signature-revoked", "stale-signature-detected"],
  "tags": ["story-complete", "product-governance"],
  "connections": {
    "scenes": [
      "scene.node-ratified",
      "scene.stale-signature-detected"
    ],
    "rules": ["rule.determinism-boundary", "rule.schema-conformance"]
  }
}
```

# Object: The Ratification Signer

> **Disabled 2026-09-24 — this capability is deprecated, not removed.** Ratification was
> not earning its place: source control already records who authorised a change and what
> changed, and a reviewed pull request is the approval. `nsm-ratify` still writes and
> removes the block, but the validator no longer verifies it (BR-S19 is DISABLED), and a
> universe carrying any `ratified` block gets one inform saying so. Re-enabling is a
> decision. Its one known precondition, BUG-A14, was fixed 2026-10-03 (ADR 0006). The rest of this node describes the capability
> as it stood, kept as history.

## What This Does

The ratification signer is `nsm-ratify` — the fourth console entrypoint alongside `nsm-validate`, `nsm-context`, and `nsm-serialize`. It records a human approval decision on a single node: `nsm-ratify <node-id>` writes a `ratified` block into the node's JSON header, and `nsm-ratify --unsign <node-id>` removes one.

The block has three fields:

| field | meaning |
|---|---|
| `by` | who approved the node |
| `on` | the date of the decision (ISO 8601) |
| `sha` | a content hash of the node taken at the moment of signing |

Signing is not authoring. The human reads the node and decides; the engine records the decision and can later report that the record no longer matches. That is a deterministic operation on the graph — the same category as validation and serialization — and it is why the signer lives in the engine rather than in each consuming repo. Recording a signature is the same act as recording an eval result: the engine writing down a fact something else established.

## The Canonicalization Contract

The `sha` is a SHA-256 hex digest of a canonical form of the node, and the canonical form is fixed permanently — changing it later breaks every signature ever written, with a failure that gives no hint why. The contract:

- **The JSON header is parsed and re-serialized deterministically** — keys sorted recursively, 2-space indent, non-ASCII characters unescaped — so insignificant re-formatting of the header (key order, spacing) never invalidates a signature.
- **Two header fields are excluded from the hash:** `ratified` (a hash cannot include itself — excluding it is what lets re-signing produce a verifiable record) and `status` (authoring completeness is orthogonal to approval; a status flip carries no content and must not invalidate a signature).
- **The prose body is hashed almost verbatim:** line endings normalized to LF, trailing whitespace stripped per line, trailing newlines collapsed to one. No other transformation — no Unicode normalization, no reflowing. The bytes the human read are the bytes the hash covers.

Everything else — every assertion, outcome, reference, and line of prose — is in. The hash covers one node and nothing else, so a late edit invalidates exactly that node's signature and nothing cascades.

## What the Signature Is Not

The hash is a convention, not cryptography. It is trivially computable, so an agent instructed to sign nodes will sign them. It catches the real and recurring failure — content edited after approval — and honest drift; it is not proof a human was involved. Git authorship remains the actual audit trail for who ran the command.

`ratified` is orthogonal to `status`. An unsigned node is simply unsigned: reportable, not wrong. The validator reports signature coverage as an inform (N of M nodes signed) and blocks only on a signature that has gone stale (BR-S19). A repo that wants *"nothing merges unless signed"* has a policy, not a rule, and expresses it in its own CI.

## What It Depends On

The signer shares its canonicalization with the validator's BR-S19 check — one fingerprint, two consumers. The staleness check is only as trustworthy as the hash the signer wrote, which is why both read the same module and neither restates the contract.

## Connections

`object.ratification-signer` is exercised by `scene.node-ratified` (the approval decision is recorded) and `scene.stale-signature-detected` (a post-approval edit is caught). It is governed by `rule.determinism-boundary` — signing and verification are deterministic graph operations — and `rule.schema-conformance` — the `ratified` block is a schema field, checked at Pass 1.
