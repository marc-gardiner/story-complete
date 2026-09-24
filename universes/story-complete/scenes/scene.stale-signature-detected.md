```json
{
  "id": "scene.stale-signature-detected",
  "type": "scene",
  "version": "1.1",
  "status": "deprecated",
  "owned_by": "story-complete-team",
  "primary_character": "character.engineering-lead",
  "location": "location.validation-pipeline",
  "object": "object.ratification-signer",
  "scene_type": ["resolution"],
  "coverage_role": "adversarial",
  "pass_threshold": 0.95,
  "prominence": "moderate",
  "preconditions": [
    {
      "source": "scene.node-ratified",
      "outcome": "node-signed"
    }
  ],
  "character_state": {
    "emotional": "trusting",
    "expectation": "The signed nodes are the nodes that were approved — the signature block sitting in each file is assumed to still describe the content around it",
    "fear": "An edit landing on approved content without anyone noticing, so the graph keeps asserting an approval that no longer describes what is there"
  },
  "character_state_after": {
    "emotional": "calibrated",
    "shift": "The validator caught the drift by name — trust in the signed set is earned per run, not assumed; the one broken signature was exactly one, and nothing cascaded"
  },
  "world_change": [
    {
      "id": "stale-signature-blocked",
      "description": "Pass 1 reports a blocking failure on the node whose ratified.sha no longer matches its current content hash — the node was edited after it was signed (BR-S19)",
      "outcome_type": "verification"
    },
    {
      "id": "drift-explained",
      "description": "The finding names the node, the field (ratified.sha), and the reason, and both resolution paths pass through a person: revert the edit, or re-read the node and re-sign it",
      "outcome_type": "explanation"
    }
  ],
  "tags": ["story-complete", "product-governance"],
  "expected_outcomes": [
    {
      "id": "scene.stale-signature-detected/o1",
      "outcome": "**Pass 1 blocks, naming the node and the field (`ratified.sha`)** — a stale signature is the one false claim in the model, and it is unmergeable until resolved."
    },
    {
      "id": "scene.stale-signature-detected/o2",
      "outcome": "**Nodes with no `ratified` block produce no finding** — unsigned is a fact, not a defect; the rule is deliberately narrower than the gap it addresses."
    },
    {
      "id": "scene.stale-signature-detected/o3",
      "outcome": "**Nodes whose signature still matches produce no finding** — a valid signature is silent; the check speaks only when the record and the content disagree."
    },
    {
      "id": "scene.stale-signature-detected/o4",
      "outcome": "**Re-signing the edited node clears the block** — a fresh `sha` over the current content restores the claim to truth."
    }
  ],
  "connections": {
    "follows_from": ["scene.node-ratified"],
    "contrasts_with": ["scene.node-ratified"],
    "rules_in_effect": [
      "rule.determinism-boundary",
      "rule.schema-conformance"
    ]
  }
}
```

# Scene: Stale Signature Detected

> **Disabled 2026-09-24 — deprecated, not removed.** Pass 1 no longer blocks on a stale
> signature (BR-S19 is DISABLED). An edited signed node now validates normally, and the
> universe gets one inform saying its `ratified` blocks are not checked. See
> `object.ratification-signer`. Kept as history.

## Setup

A node was signed in `scene.node-ratified` — it carries `ratified: { by, on, sha }`. Since then, someone edited it. Maybe a rename swept through the universe, maybe an agent "improved" the prose, maybe a well-intentioned fix landed on approved content. The edit itself may even be correct. What is no longer correct is the file's claim: it asserts that a human approved this content, and this is not the content they approved.

{{character.name}} runs the validator — or CI runs it on the pull request that carries the edit.

## The Interaction

Pass 1 reaches the node, recomputes its content hash — same canonicalization the signer used: header parsed and key-sorted, `ratified` and `status` excluded, body normalized for line endings and trailing whitespace — and compares it to `ratified.sha`.

They do not match. Pass 1 emits a blocking failure naming the node:

```
[BLOCK]  object.booking  [ratified.sha]
         ratified.sha does not match the node's current content hash — the node
         was edited after it was signed (BR-S19)
```

The blast radius is exactly one node. The hash covers that node's content and nothing else, so a late edit rots one signature — never a cascade, never silent.

The resolution is a human decision, not a mechanical one: either the edit was wrong (revert it; the signature matches again) or the edit was right (re-read the node and re-sign it — `nsm-ratify <node-id>` writes a fresh hash). Both paths pass back through a person, which is the point.

## Expected Outcomes

- **Pass 1 blocks, naming the node and the field (`ratified.sha`)** — a stale signature is the one false claim in the model, and it is unmergeable until resolved.
- **Nodes with no `ratified` block produce no finding** — unsigned is a fact, not a defect; the rule is deliberately narrower than the gap it addresses.
- **Nodes whose signature still matches produce no finding** — a valid signature is silent; the check speaks only when the record and the content disagree.
- **Re-signing the edited node clears the block** — a fresh `sha` over the current content restores the claim to truth.

## When It Goes Wrong

**The signature is "fixed" by hand.** Someone pastes a recomputed hash into `ratified.sha` without re-reading the node. The block clears — the hash is a convention, not cryptography, and it cannot prevent this. What remains is the git history: the commit that touched only the `sha` field, under an author name, is its own confession.

**The coupling temptation.** Someone proposes "`active` should imply signed" so unsigned nodes fail too. That imports a campaign's scaffolding as schema semantics: it would relax stub enforcement wherever nodes get flipped to `draft` for the burn-down, and fail every universe that has not opted into signing. An unsigned node is not a violation. Only the stale signature blocks.

**The canonicalization is changed.** A later "cleanup" of the hash function breaks every signature ever written at once, with a failure that gives no hint why. The canonicalization contract is fixed permanently — that is why it is documented on `object.ratification-signer` as a contract, not an implementation detail.

## World Change

After this scene, the universe has `object.ratification-signer` outcome `stale-signature-detected`: the drift between an approval record and the content it claims to describe is a named, blocking, per-node finding — caught by the deterministic validator, not by process discipline.

## Connections

This scene follows from `scene.node-ratified` — a signature must exist before it can go stale. It contrasts with it: same character, same object, but where the signing scene records a claim, this scene catches the claim after it has silently become false.
