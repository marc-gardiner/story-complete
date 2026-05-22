```json
{
  "id": "universe.three-pigs",
  "type": "universe",
  "version": "1.0",
  "status": "active",
  "genre": "serialized-drama",
  "universe_role": "standard",
  "owned_by": "story-team",
  "assertions": [
    {
      "id": "assert.wolf-scenes-reference-structural-integrity",
      "type": "all_reference",
      "description": "Every wolf challenge scene must reference rule.structural-integrity — the physics of shelter failure is the central rule of this world and must be exercised in every confrontation.",
      "subjects": [
        "scene.wolf-challenges-straw-house",
        "scene.wolf-challenges-stick-house",
        "scene.wolf-challenges-brick-house"
      ],
      "field": "connections.rules_in_effect",
      "target": "rule.structural-integrity"
    },
    {
      "id": "assert.straw-house-declares-first-pig-escaped",
      "type": "outcome_exists",
      "description": "scene.wolf-challenges-straw-house must declare the first-pig-escaped outcome — it is the typed precondition source for the stick-house challenge.",
      "subject": "scene.wolf-challenges-straw-house",
      "outcome": "first-pig-escaped"
    },
    {
      "id": "assert.stick-house-declares-both-pigs-escaped",
      "type": "outcome_exists",
      "description": "scene.wolf-challenges-stick-house must declare the both-pigs-escaped outcome — it is the typed precondition source for the brick-house challenge.",
      "subject": "scene.wolf-challenges-stick-house",
      "outcome": "both-pigs-escaped"
    },
    {
      "id": "assert.brick-house-declares-held",
      "type": "outcome_exists",
      "description": "scene.wolf-challenges-brick-house must declare the brick-house-held outcome — it is the resolution of the survival arc.",
      "subject": "scene.wolf-challenges-brick-house",
      "outcome": "brick-house-held"
    }
  ]
}
```

# Universe: Three Little Pigs

The Three Little Pigs is a POC/demo universe illustrating Story Complete graph mechanics using a well-known folk narrative. This node declares the domain invariants that are not derivable from generic schema checks.

## Invariants

**All wolf challenge scenes are governed by structural integrity.** `rule.structural-integrity` encodes the physics of this world: `material_strength <= breath_load` → collapse. Every confrontation scene must exercise this rule. A challenge scene that omits it has removed the causal mechanism that makes the outcome deterministic.

**The outcome chain is mandatory.** The three wolf challenge scenes form a typed precondition chain: `first-pig-escaped` → `both-pigs-escaped` → `brick-house-held`. Each outcome is the precondition source for the next scene. If any outcome is removed or renamed, the chain breaks and the downstream scenes become orphaned. These assertions make those dependencies machine-checked.
