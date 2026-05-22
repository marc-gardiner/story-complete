```json
{
  "id": "universe.requirements-conflict",
  "type": "universe",
  "version": "1.0",
  "status": "active",
  "genre": "contract",
  "universe_role": "test-fixture",
  "owned_by": "product-team",
  "tags": ["requirements-conflict", "contract", "product-governance"],
  "assertions": [
    {
      "id": "assert.req-scenes-reference-non-contradiction",
      "type": "all_reference",
      "description": "Every requirement scene must reference rule.requirement-non-contradiction — the physics of this world is that contradictory requirements cannot coexist in the approved set.",
      "subjects": [
        "scene.performance-req-approved",
        "scene.completeness-req-conflict-flagged"
      ],
      "field": "connections.rules_in_effect",
      "target": "rule.requirement-non-contradiction"
    },
    {
      "id": "assert.design-scenes-reference-nfr-precedence",
      "type": "all_reference",
      "description": "Every design review scene must reference rule.nfr-precedence — any design evaluated against requirements must acknowledge that NFRs take precedence when they conflict with functional requirements.",
      "subjects": [
        "scene.design-proposal-submitted",
        "scene.design-accepted",
        "scene.freshness-breach-detected"
      ],
      "field": "connections.rules_in_effect",
      "target": "rule.nfr-precedence"
    },
    {
      "id": "assert.performance-req-declares-approved",
      "type": "outcome_exists",
      "description": "scene.performance-req-approved must declare the requirement-approved outcome — it is the typed precondition source for both the conflict detection scene and the design proposal scene.",
      "subject": "scene.performance-req-approved",
      "outcome": "requirement-approved"
    },
    {
      "id": "assert.conflict-scene-declares-conflict-flagged",
      "type": "outcome_exists",
      "description": "scene.completeness-req-conflict-flagged must declare the conflict-flagged outcome — it is the resolution signal that the registry has detected a contradiction in the approved set.",
      "subject": "scene.completeness-req-conflict-flagged",
      "outcome": "conflict-flagged"
    },
    {
      "id": "assert.breach-scene-declares-breach-detected",
      "type": "outcome_exists",
      "description": "scene.freshness-breach-detected must declare the breach-detected outcome — it is the resolution signal that the design has violated an approved requirement.",
      "subject": "scene.freshness-breach-detected",
      "outcome": "breach-detected"
    }
  ]
}
```

# Universe: Requirements Conflict

Requirements Conflict is a product governance universe demonstrating the `contract` genre profile. It models the scenario where a Product Manager authors requirements that conflict with each other, then evaluates a design that violates one of those requirements.

This universe is specifically authored to exercise two NSM validator behaviours:
- `contradicts`-as-warning: two requirement scenes and two design scenes carry `contradicts` edges without `resolution_note`. In the `contract` genre, this fires a validator warning rather than a block — conflicts between requirements are legal risk signals requiring human review, not hard design errors.
- Breach scene requirement: the `adversarial_scene_required: blocking` check requires every story to include an adversarial scene. Both stories satisfy this with a scene representing the conflict or violation outcome.

## Invariants

**All requirement scenes are governed by the non-contradiction rule.** `rule.requirement-non-contradiction` encodes the physics of this world: no two requirements in the approved set may assert mutually exclusive world states. A scene that omits this rule has removed the causal mechanism that makes conflicts detectable.

**All design review scenes are governed by NFR precedence.** `rule.nfr-precedence` declares that NFRs take precedence over functional requirements when they conflict. A design review that ignores this rule can approve a design that violates the contract.

**The outcome chain is mandatory.** `scene.performance-req-approved` must declare `requirement-approved` — it is the typed precondition source for both the conflict detection path and the design review story. `scene.completeness-req-conflict-flagged` must declare `conflict-flagged`. `scene.freshness-breach-detected` must declare `breach-detected`. If any of these outcomes is removed or renamed, downstream scenes become orphaned.
