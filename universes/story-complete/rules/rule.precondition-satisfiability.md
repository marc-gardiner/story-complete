```json
{
  "id": "rule.precondition-satisfiability",
  "type": "rule",
  "version": "1.0",
  "status": "active",
  "owned_by": "story-complete-team",
  "category": "reliability",
  "assertion": "Every scene precondition must be producible by the world_change of some scene already executed on a path reaching this scene: a scene earlier in the consuming story, or any scene of a story transitively upstream via follows_from. A precondition no such scene can satisfy is an orphaned scene â€” the scene is structurally unreachable. In an episodic universe the upstream clause does not apply; stories stand alone.",
  "applies_to": ["object.nsm-validator"],
  "review_frequency": "on-architecture-change",
  "mitigation": "Every typed { source, outcome } precondition must reference a scene that declares the named outcome in world_change[]. Prose-only preconditions degrade to non-deterministic resolution and do not block merge but warn. A story's typed entry_conditions are held to the same contract: the source must be a participating node that declares the named outcome (BR-I23).",
  "tags": ["story-complete", "product-governance"]
}
```

# Rule: Precondition Satisfiability

## The World Physics

In a Story Complete universe, scenes are not independent events â€” they are state transitions. A scene describes what happens *given* a specific world state. If that world state can never be reached, the scene can never occur. A spec that contains unreachable scenes has made a claim about the product that the product cannot satisfy.

**The full assertion:** `{{self.assertion}}`

This rule is enforced by Pass 3. When the validator builds the scene graph, it traces every precondition back to a `world_change` in a scene that has already executed. If no such world change exists on any path reaching this scene, the precondition is orphaned. Orphaned preconditions are blocking â€” not warnings.

## What Counts As "Already Executed"

Two paths reach a scene, and the rule reads both.

**Within the consuming story**, order is what matters: only scenes earlier in `scenes[]` have run. A scene cannot depend on one that follows it.

**Across a story boundary**, the whole upstream story has run. When story B declares `follows_from: [story.A]`, every scene of A precedes every scene of B, so any scene of A can satisfy a precondition in B. Position is deliberately *not* checked here: the graph carries no global scene ordering, and inventing one to compare scenes in different stories would assert a sequence the author never declared. The traversal is transitive, so B may also draw on whatever A itself follows from.

This is what makes the typed form usable across a story boundary. Before it, the only way to express a cross-story dependency was a prose precondition plus the story's `entry_conditions` — and a prose precondition is not a weaker typed one, it is outside the graph entirely. The narrower rule was therefore pushing exactly the dependencies that most needed checking into the one form nothing checks.

**Episodic universes are the exception.** When the genre profile declares `coherence_model: episodic`, stories are self-contained by design and may not depend on each other's outcomes — a scene reaching into another story is the defect this rule exists to catch, and only the same-story chain resolves.

**A story's typed entry conditions are the same claim at the story's door.** A story may declare `entry_conditions: [{ source, outcome }]` — the schema calls them a scene precondition applied to the whole journey — and they are checked as one (BR-I23): the source must be a node, it must participate (a stub or retired node produces no world state), and it must declare the outcome by the same per-source rule a scene precondition uses. Before BR-I23 nothing read them: a deleted source or a misspelled outcome validated clean, which made the typed form at a story boundary exactly as unchecked as the prose form it replaced. A null or blank `outcome` is Pass 1's (BR-S24), for stories as for scenes.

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

