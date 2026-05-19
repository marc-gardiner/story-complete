```json
{
  "id": "rule.contradiction-must-resolve",
  "type": "rule",
  "version": "1.0",
  "status": "active",
  "owned_by": "story-complete-team",
  "category": "reliability",
  "assertion": "Any scene with a connections.contradicts entry is merge-blocked until the contradiction is resolved: one scene is corrected, or a design decision is documented in both scenes and the contradicts connection is removed.",
  "applies_to": ["object.universe-graph"],
  "review_frequency": "every-sprint",
  "mitigation": "Document the design decision explicitly: which scene's outcome was wrong, what was decided, and why. Update both scenes to reflect the decision. Remove the contradicts connection. The documented decision is the resolution — not its deletion.",
  "actant_roles": {
    "story.contradiction-resolution": "Opponent",
    "story.validation-driven-iteration": "Helper"
  },
  "tags": ["story-complete", "product-governance"]
}
```

# Rule: Contradiction Must Resolve

## The World Physics

In this story-world, a contradiction cannot survive a merge. A `contradicts` connection is not a label or a note — it is a merge block. The product-spec genre treats `contradicts_unresolved` as blocking. A PR containing a scene with an unresolved `contradicts` connection cannot merge until the contradiction is resolved.

**The full assertion:** `{{self.assertion}}`

The `contradicts` connection exists to make product design disagreements visible. When two scenes produce outcomes that cannot both be true, the author declares a `contradicts` connection. This makes the conflict explicit in the graph. The validator reports it. The PR cannot merge.

Resolution is not the deletion of one scene. Resolution is a documented decision: what was the disagreement, what was decided, and why. The design decision is the artifact. The scenes are updated to reflect it. The `contradicts` connection is removed only after the decision is documented in both scenes.

## Why This Rule Exists

Undocumented contradictions are invisible technical debt. Two scenes with conflicting outcomes that are not connected by a `contradicts` edge are a spec that passes validation but contains a design inconsistency the author may not know about. When the implementation tries to satisfy both scenes, one of them will fail — at runtime, in testing, or in a stakeholder review.

The `contradicts` mechanism moves the detection of this failure from runtime to authoring time. The cost of detecting a contradiction during spec authoring is a conversation. The cost of detecting it in staging is a sprint.

The merge block is the enforcement mechanism. Without it, contradictions can be noted and deferred indefinitely. With it, deferral has a cost: the PR does not merge.

## When the Rule Breaks

Removing a `contradicts` connection without documenting a design decision is the violation. The graph appears clean. The contradiction is still present, just invisible.

**Mitigation:** `{{self.mitigation}}`

## Applies To

This rule governs `{{self.applies_to.0}}`. It applies in the product-spec genre (where `contradicts_unresolved` is blocking) and as a warning in the contract genre. The rule's actant role in `story.contradiction-resolution` is Opponent — it is the constraint that forces the resolution.
