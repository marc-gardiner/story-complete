```json
{
  "id": "story.ratification",
  "type": "story",
  "version": "1.1",
  "status": "deprecated",
  "owned_by": "story-complete-team",
  "character": "character.engineering-lead",
  "story_type": "core-journey",
  "scenes": [
    "scene.node-ratified",
    "scene.stale-signature-detected"
  ],
  "entry_conditions": [
    "the universe passes all four validation passes — signing content that has not validated records approval of a structure that may not survive the fixes"
  ],
  "world_effects": [
    "approved nodes carry a durable, per-node ratification record — { by, on, sha } — living in the file itself, in git, with the content it approves",
    "any post-approval edit to a signed node is a blocking Pass 1 finding on exactly that node (BR-S19); an unsigned node produces no finding",
    "signature coverage is reported as an inform (N of M nodes signed) — the engine reports the number, the consuming repo's CI sets the bar"
  ],
  "decision_log": "follows_from story.validation-driven-iteration: ratification is a decision about content the validator has already confirmed is structurally sound — signing an unvalidated node records approval of content whose structural fixes may rewrite it, forcing an immediate re-sign. State dependency: the entry condition requires a green four-pass run, which is that story's terminal world effect.",
  "emotional_arc": [
    {
      "scene": "scene.node-ratified",
      "beat": "commitment — reading the node as content and recording the decision where the content lives; approval stops being implicit in status: active and becomes a claim the validator can check"
    },
    {
      "scene": "scene.stale-signature-detected",
      "beat": "vigilance rewarded — the drift between an approval record and the content it describes is caught by name, per node, by the deterministic pipeline rather than by anyone's memory"
    }
  ],
  "tags": ["story-complete", "product-governance"],
  "connections": {
    "follows_from": ["story.validation-driven-iteration"]
  }
}
```

# Story: Ratification

> **Disabled 2026-09-24 — deprecated, not removed.** This journey is no longer part of
> managing a universe. Source control records who authorised a change and what changed, and
> a reviewed pull request is the approval. The validator no longer checks signatures
> (BR-S19 is DISABLED). See `object.ratification-signer`. Kept as history.

## The Journey

The validator's green run asserts structure: every node parses, every reference resolves, every precondition is satisfiable. It asserts nothing about approval. `status: active` means "authored — not stub, not draft," and it is set by whoever wrote the file, which increasingly means an agent, in bulk. Every downstream claim rests on the graph being authoritative, and validating the relationships between assertions nobody has verified is a weaker claim than it looks.

This story closes that gap without coupling approval to authoring state. {{character.name}} reads a node as content and signs it — the engine records `ratified: { by, on, sha }` in the node's header, where `sha` is a content hash taken at that moment (`scene.node-ratified`). From then on the claim is checkable: an edit landing on the signed node breaks exactly that node's signature, and Pass 1 blocks it by name (`scene.stale-signature-detected`).

The rule is deliberately narrower than the gap it addresses. An unsigned node is unsigned — a fact the coverage inform reports, not a defect the validator punishes. The only thing that blocks is the one false claim in the model: a signature that no longer matches the node it sits on.

## Why the Story Follows Validation

Signing precedes nothing and follows everything. A node signed before validation may be rewritten by the structural fixes the validator demands, rotting the signature immediately and teaching the team that signatures are noise. The entry condition — a green four-pass run — is the terminal world effect of `story.validation-driven-iteration`, which is why the dependency is state, not sequencing preference.

## Success Criteria

The story succeeds when approval is a first-class, per-node, machine-checkable record: signing is one command, staleness is a blocking finding on exactly the drifted node, unsigned coverage is a number the team can see, and none of it touches `status` or fails a universe that has not opted in.
