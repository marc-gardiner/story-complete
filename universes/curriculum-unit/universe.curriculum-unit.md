```json
{
  "id": "universe.curriculum-unit",
  "type": "universe",
  "version": "1.0",
  "status": "active",
  "genre": "serialized-drama",
  "universe_role": "standard",
  "owned_by": "curriculum-unit",
  "tags": ["curriculum-unit", "serialized-drama", "learning-design"],
  "assertions": [
    {
      "id": "assert.mastery-check-declares-mastery-demonstrated",
      "type": "outcome_exists",
      "description": "scene.foundations-mastery-check must declare the mastery-demonstrated outcome in world_change — it is the typed precondition source for the Lesson 2 gate. Removing or renaming this outcome orphans story.data-interpretation-lesson.",
      "subject": "scene.foundations-mastery-check",
      "outcome": "mastery-demonstrated"
    },
    {
      "id": "assert.mastery-failure-declares-mastery-failed",
      "type": "outcome_exists",
      "description": "scene.foundations-mastery-failure must declare the mastery-failed outcome in world_change — it is the typed precondition source for the remediation gate. Removing or renaming this outcome orphans story.lesson-remediation.",
      "subject": "scene.foundations-mastery-failure",
      "outcome": "mastery-failed"
    },
    {
      "id": "assert.remediation-cycle-declares-remediation-complete",
      "type": "outcome_exists",
      "description": "scene.remediation-cycle must declare the remediation-complete outcome — it is the typed precondition source for scene.remediation-reassessment. Without it, the re-attempt scene has no satisfying precondition.",
      "subject": "scene.remediation-cycle",
      "outcome": "remediation-complete"
    },
    {
      "id": "assert.prerequisite-gate-covers-all-assessment-scenes",
      "type": "all_reference",
      "description": "Every mastery check scene must reference rule.prerequisite-gate — the gate is the enforcement mechanism; a check that omits the rule has removed the physical constraint that makes the curriculum sequential.",
      "subjects": [
        "scene.foundations-mastery-check",
        "scene.foundations-mastery-failure",
        "scene.interpretation-mastery-check",
        "scene.remediation-reassessment"
      ],
      "field": "connections.rules_in_effect",
      "target": "rule.prerequisite-gate"
    },
    {
      "id": "assert.remediation-required-covers-failure-scenes",
      "type": "all_reference",
      "description": "Every scene that produces a mastery-failed verdict must reference rule.remediation-required — the rule is what activates the mandatory re-engagement constraint; omitting it from a failure scene removes the gate on immediate re-attempts.",
      "subjects": [
        "scene.foundations-mastery-failure",
        "scene.remediation-reassessment"
      ],
      "field": "connections.rules_in_effect",
      "target": "rule.remediation-required"
    }
  ]
}
```

# Universe: Curriculum Unit

Curriculum Unit is a learning design universe demonstrating the `serialized-drama` genre profile. It models a two-lesson data literacy curriculum in which a novice learner progresses through concept introduction, practice, and gated assessment. Lessons are strictly sequential — Lesson 2 is inaccessible without demonstrated mastery of Lesson 1.

This universe is specifically authored to exercise two NSM validator behaviours not covered by prior test universes:

- **Prerequisite chains**: `scene.interpretation-concept-introduction` is gated by a typed precondition `{ source: scene.foundations-mastery-check, outcome: mastery-demonstrated }`. This tests continuous world-state accumulation across story boundaries — a learner's prior verdict directly governs what is reachable next.
- **Serialized character development**: the learner's emotional and knowledge state accumulates across all three stories. Unlike episodic-comedy (which resets), every scene in this universe builds on what came before. The emotional arcs across `story.data-foundations-lesson` and `story.data-interpretation-lesson` form a continuous arc from anxious to confident.

Additionally exercises `adversarial_scene_required: blocking` — the strictest genre coverage requirement. Every story contains at least one adversarial or recovery scene: `scene.foundations-mastery-failure` in the onboarding story, `story.lesson-remediation` as the recovery story, and the fail path in `scene.interpretation-mastery-check` in the core journey.

## Invariants

**The prerequisite chain is the load-bearing structure.** `scene.interpretation-concept-introduction` must declare a typed precondition for `mastery-demonstrated` from `scene.foundations-mastery-check`. `scene.remediation-cycle` must declare a typed precondition for `mastery-failed` from `scene.foundations-mastery-failure`. These two preconditions are the entire prerequisite enforcement mechanism — remove either and the chain breaks.

**All mastery check scenes must reference rule.prerequisite-gate.** The gate is the physical constraint that makes the curriculum sequential. A check scene that omits the rule has decoupled the assessment from the enforcement mechanism.

**All failure scenes must reference rule.remediation-required.** The rule activates the mandatory re-engagement constraint. A failure scene that omits it removes the gate on immediate re-attempts, allowing the learner to guess again without returning to the material.

**The outcome chain is mandatory.** `scene.foundations-mastery-check` must declare `mastery-demonstrated`. `scene.foundations-mastery-failure` must declare `mastery-failed`. `scene.remediation-cycle` must declare `remediation-complete`. These three outcomes are the typed precondition sources for all downstream gates — remove or rename any of them and a story's entry conditions become unsatisfiable.
