# Universe: Curriculum Unit

**Genre:** `serialized-drama`
**Coherence model:** `continuous`
**Scale:** Small (8 scenes, 3 stories)
**Phase:** 1 — Node Extraction (stubs)

## Purpose

Validates two NSM behaviours not covered by prior test universes:

1. **Prerequisite chains** — Lesson 2 is gated behind a mastery-demonstrated outcome from Lesson 1. This exercises typed preconditions with continuous world-state accumulation.
2. **Serialized character development** — the learner's knowledge and emotional state carry forward across lessons. Unlike episodic-comedy (which resets), every scene in this universe builds on what came before.

Additionally exercises `adversarial_scene_required: blocking` — the strictest coverage requirement in the genre registry. Every story must include an adversarial scene.

## Node Counts

| Type | Count | Nodes |
|---|---|---|
| Characters | 1 | `character.novice-learner` |
| Locations | 2 | `location.lesson-module`, `location.assessment-space` |
| Objects | 3 | `object.concept-lesson`, `object.practice-exercise`, `object.mastery-check` |
| Rules | 2 | `rule.prerequisite-gate`, `rule.remediation-required` |
| Stories | 3 | `story.data-foundations-lesson`, `story.data-interpretation-lesson`, `story.lesson-remediation` |
| Scenes | 8 | see scenes/ |

## Story Structure

```
story.data-foundations-lesson (onboarding)
  scene.first-concept-introduction        [threshold]
  scene.foundations-practice              [standard]
  scene.foundations-mastery-check         [resolution — happy path]
  scene.foundations-mastery-failure       [resolution — adversarial]
        |
        | mastery-demonstrated
        ↓
story.data-interpretation-lesson (core-journey)
  scene.interpretation-concept-introduction  [threshold]
  scene.interpretation-mastery-check         [resolution]

        | mastery-failed (from either lesson)
        ↓
story.lesson-remediation (recovery)
  scene.remediation-cycle                 [threshold]
  scene.remediation-reassessment          [resolution]
```

## Key Invariants

- `scene.interpretation-concept-introduction` is only reachable when `scene.foundations-mastery-check` has produced `mastery-demonstrated`
- `scene.remediation-cycle` is only reachable when a mastery-failed outcome has been produced
- Every story contains at least one adversarial scene (enforced as blocking in serialized-drama)

## Source

This is a purpose-built NSM test universe — no external canonical source material.
