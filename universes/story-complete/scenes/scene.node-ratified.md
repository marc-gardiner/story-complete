```json
{
  "id": "scene.node-ratified",
  "type": "scene",
  "version": "1.1",
  "status": "deprecated",
  "owned_by": "story-complete-team",
  "primary_character": "character.engineering-lead",
  "location": "location.review-session",
  "object": "object.ratification-signer",
  "scene_type": ["threshold"],
  "coverage_role": "happy-path",
  "pass_threshold": 0.9,
  "prominence": "moderate",
  "preconditions": [
    "the universe passes all four validation passes (scene.universe-fixture-passes outcome: validation-complete)"
  ],
  "character_state": {
    "emotional": "attentive",
    "expectation": "The node in front of them says what it should say — but nothing in the graph currently records that anyone with authority has read it and agreed",
    "fear": "Approving content in bulk, by implication, because status: active looks like sign-off when it only means 'not stub, not draft'"
  },
  "character_state_after": {
    "emotional": "committed",
    "shift": "The decision is recorded where the content lives; if the content changes after this moment, the record will say so by itself"
  },
  "world_change": [
    {
      "id": "node-signed",
      "description": "The node carries a ratified block — { by, on, sha } — where sha is the content hash of the node at signing time, computed with the ratified block and status field excluded; the block is the observable delivery: a durable approval record in the file, in git, with the content it approves",
      "outcome_type": "signal"
    }
  ],
  "tags": ["story-complete", "product-governance", "happy-path"],
  "expected_outcomes": [
    {
      "id": "scene.node-ratified/o1",
      "outcome": "**The node carries a `ratified` block with `by`, `on`, and `sha`** — the approval decision is durable in the file itself, in git, with the content it approves."
    },
    {
      "id": "scene.node-ratified/o2",
      "outcome": "**Re-running the validator immediately after signing reports the signature valid** — the hash the signer wrote is the hash the checker computes; both read the same canonicalization module."
    },
    {
      "id": "scene.node-ratified/o3",
      "outcome": "**Re-signing an unchanged node produces the same `sha`** — the hash is deterministic; signing is idempotent on content."
    },
    {
      "id": "scene.node-ratified/o4",
      "outcome": "**The validator reports signature coverage as an inform (N of M nodes signed)** — the engine reports the number; whether the number is acceptable is the consuming repo's policy, not the engine's rule."
    }
  ],
  "connections": {
    "follows_from": ["scene.universe-fixture-passes"],
    "leads_to": ["scene.stale-signature-detected"],
    "rules_in_effect": [
      "rule.determinism-boundary",
      "rule.schema-conformance"
    ]
  }
}
```

# Scene: Node Ratified

> **Disabled 2026-09-24 — deprecated, not removed.** `nsm-ratify` still writes the block,
> but nothing checks it any more, and the signature-coverage inform is gone (BR-S19 is
> DISABLED). See `object.ratification-signer`. Kept as history.

## Setup

The universe validates green — all four passes complete (`scene.universe-fixture-passes` outcome `validation-complete`). Structurally, nothing is wrong. But {{character.name}} knows what the green run does and does not assert: every `status: active` in the universe says "authored — not stub, not draft," and it was set by whoever wrote the file. Increasingly that means an agent, in bulk. No field anywhere records that a human read a node and agreed with it.

{{character.name}} is in `location.review-session` with one node open — reading it in full, as content, not as structure. The question on the table is not "does this parse" (the validator answered that) but "is this what we mean?"

## The Interaction

{{character.name}} decides the node says what it should say, and records the decision:

```
nsm-ratify object.booking
```

The engine computes the node's content hash — the JSON header parsed and key-sorted, the prose body normalized for line endings and trailing whitespace, the `ratified` block and `status` field excluded — and writes the signature into the node's header:

```json
"ratified": { "by": "Priya", "on": "2026-07-17", "sha": "9f2a…" }
```

Nothing else changes. `status` is untouched — approval is orthogonal to authoring completeness, and the presence of the block *is* the ratification state. There is nothing to derive and no second source to keep in sync.

If the decision is later reversed, `nsm-ratify --unsign object.booking` removes the block, and the node is unsigned again — a fact, not a defect.

## Expected Outcomes

- **The node carries a `ratified` block with `by`, `on`, and `sha`** — the approval decision is durable in the file itself, in git, with the content it approves.
- **Re-running the validator immediately after signing reports the signature valid** — the hash the signer wrote is the hash the checker computes; both read the same canonicalization module.
- **Re-signing an unchanged node produces the same `sha`** — the hash is deterministic; signing is idempotent on content.
- **The validator reports signature coverage as an inform (N of M nodes signed)** — the engine reports the number; whether the number is acceptable is the consuming repo's policy, not the engine's rule.

## When It Goes Wrong

**The node id does not resolve.** `nsm-ratify object.bokking` finds no node with that id in the universe root. The engine reports the id and resolves nothing — it never guesses at a near-match, because signing the wrong node is worse than signing none.

**The node's header cannot be parsed.** A node that fails BR-S18 cannot be signed — there is no header to write the block into, and no trustworthy content to hash. The engine reports the parse error and writes nothing.

**Someone treats the signature as proof of human review.** The hash is a convention, not cryptography — an agent instructed to sign nodes will sign them. The signature asserts *this content has not changed since the record was written*; git authorship is the audit trail for who wrote the record.

## World Change

After this scene, the node carries `object.ratification-signer` outcome `node-signed`. The graph now records an approval claim that the validator can check forever after: any future edit to this node breaks exactly this node's signature and nothing else.

## Connections

This scene follows from `scene.universe-fixture-passes` — signing content that has not passed validation records approval of a structure that may not survive the fixes. It leads to `scene.stale-signature-detected`, the adversarial case: what the signature is *for*.
