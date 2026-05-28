```json
{
  "id": "rule.precondition-satisfiability",
  "type": "rule",
  "version": "1.0",
  "status": "active",
  "owned_by": "story-complete-team",
  "category": "reliability",
  "assertion": "Every scene precondition must be producible by the world_change of some scene appearing earlier in a story containing this scene. A precondition that no prior scene can satisfy is an orphaned scene â€” the scene is structurally unreachable.",
  "applies_to": ["object.nsm-validator"],
  "review_frequency": "on-architecture-change",
  "mitigation": "Every typed { source, outcome } precondition must reference a scene that declares the named outcome in world_change[]. Prose-only preconditions degrade to non-deterministic resolution and do not block merge but warn.",
  "tags": ["story-complete", "product-governance"]
}
```

# Rule: Precondition Satisfiability

## The World Physics

In a Story Complete universe, scenes are not independent events â€” they are state transitions. A scene describes what happens *given* a specific world state. If that world state can never be reached, the scene can never occur. A spec that contains unreachable scenes has made a claim about the product that the product cannot satisfy.

**The full assertion:** `{{self.assertion}}`

This rule is enforced by Pass 3. When the validator builds the scene graph, it traces every precondition back to a `world_change` in a prior scene. If no such world change exists anywhere in the scene's story chain, the precondition is orphaned. Orphaned preconditions are blocking â€” not warnings.

## Two Precondition Forms

**Typed preconditions** â€” `{ source: "scene.X", outcome: "outcome-id" }` â€” are fully deterministic. The validator looks up `outcome-id` in `scene.X`'s `world_change[]` array. Either it exists or it does not. No prose reading required.

**Prose preconditions** â€” `"character has completed profile"` â€” are non-deterministic. The validator cannot confirm satisfiability without LLM reasoning. These do not block, but scenes that depend exclusively on prose preconditions cannot guarantee structural reachability. The upgrade path is: add `world_change` to the source scene, add a typed precondition to the consumer.

## Why This Rule Is a Block, Not a Warn

An orphaned scene is not a quality issue â€” it is a structural impossibility. A spec that includes it is describing a scenario that cannot occur given the product's own world model. Shipping an orphaned scene means the team is specifying behaviour in a world state that can never exist.

## Connections

```json
{
  "rules": [],
  "applies_to": ["object.nsm-validator"]
}
```

