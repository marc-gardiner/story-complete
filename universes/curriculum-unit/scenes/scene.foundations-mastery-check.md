```json
{
  "id": "scene.foundations-mastery-check",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "primary_character": "character.novice-learner",
  "location": "location.assessment-space",
  "object": "object.mastery-check",
  "scene_type": ["resolution", "happy-path"],
  "owned_by": "curriculum-unit",
  "tags": ["curriculum-unit", "happy-path"],
  "pass_threshold": 0.85,
  "prominence": "major",
  "preconditions": [
    "character has completed the Lesson 1 practice exercise (scene.foundations-practice outcome: exercise-completed)"
  ],
  "world_change": [
    {
      "id": "mastery-demonstrated",
      "description": "The learner has scored at or above the pass threshold — Lesson 1 mastery is on record and Lesson 2 is now unlocked",
      "outcome_type": "verification"
    },
    {
      "id": "lesson-1-complete",
      "description": "Lesson 1 is formally complete — the learner's record shows a passing verdict with a timestamp",
      "outcome_type": "state-change"
    }
  ],
  "character_state": {
    "emotional": "anxious",
    "expectation": "the questions will expose gaps the practice exercise did not reveal",
    "fear": "passing the practice but failing the real check — not actually understanding, just pattern-matching"
  },
  "character_state_after": {
    "emotional": "confident",
    "shift": "the score confirmed what the practice suggested — the concept is understood, not just recognised; Lesson 2 is within reach"
  },
  "expected_outcomes": [
    {
      "id": "scene.foundations-mastery-check/o1",
      "outcome": "outcome: The check is scored and a pass/fail verdict is rendered immediately on submission severity: blocking"
    },
    {
      "id": "scene.foundations-mastery-check/o2",
      "outcome": "outcome: A passing score (≥ pass threshold) unlocks Lesson 2 and records lesson-1-complete in the learner's progress record severity: blocking"
    },
    {
      "id": "scene.foundations-mastery-check/o3",
      "outcome": "outcome: The questions are scenario-based and require applying the concept, not recalling the lesson's exact wording severity: blocking"
    },
    {
      "id": "scene.foundations-mastery-check/o4",
      "outcome": "outcome: The learner can see their score and the pass threshold — not just pass or fail in isolation severity: warning"
    }
  ],
  "connections": {
    "follows_from": ["scene.foundations-practice"],
    "leads_to": ["scene.interpretation-concept-introduction"],
    "contrasts_with": ["scene.foundations-mastery-failure"],
    "rules_in_effect": ["rule.prerequisite-gate"]
  }
}
```

# Scene: Foundations Mastery Check

## Setup

You have completed the Lesson 1 practice exercise and received feedback on your answers. You feel cautiously prepared — you understood most of the feedback, and the one question you got wrong made sense in retrospect. The mastery check now appears unlocked. You know this is not a practice — the result will be recorded. You open the check and see five questions. None of the questions look identical to the practice exercise, but the underlying concepts are the same ones you have been working with.

## The Interaction

The check presents five scenario-based questions, not recall questions. Each presents a brief description of a workplace situation and asks the learner to identify what is data, what is not, and what could be made into data with the right observation practice. The learner works through the questions at their own pace. On submission, the system scores the check and renders the result: four of five correct — 80% — against a pass threshold of 75%. A green confirmed badge appears next to Lesson 1 in the curriculum sidebar. The score is recorded in the learner's progress record. A prompt appears: "Lesson 2 is now available."

## Expected Outcomes

- outcome: The check is scored and a pass/fail verdict is rendered immediately on submission
  severity: blocking
- outcome: A passing score (≥ pass threshold) unlocks Lesson 2 and records lesson-1-complete in the learner's progress record
  severity: blocking
- outcome: The questions are scenario-based and require applying the concept, not recalling the lesson's exact wording
  severity: blocking
- outcome: The learner can see their score and the pass threshold — not just pass or fail in isolation
  severity: warning

## When It Goes Wrong

**The learner passes the check but cannot explain why.** The system renders a passing score, but on review the learner answered two questions correctly by elimination, not by understanding. The pass verdict is technically valid but the learner carries a fragile understanding into Lesson 2. This is not a system failure — it is an assessment design signal: the questions may be too elimination-friendly.

**Technical failure during submission.** The learner submits the check but the network drops during scoring. The check re-renders as incomplete and the learner is asked to re-submit. Their answers are preserved; no data is lost. The re-submission succeeds and produces a normal verdict.

## World Change

Lesson 1 is complete. The learner holds a recorded mastery-demonstrated verdict. The prerequisite gate for Lesson 2 is satisfied — `scene.interpretation-concept-introduction` is now reachable. The learner's progress record reflects a passing Lesson 1 timestamp.

## Connections

- Follows from: `scene.foundations-practice`
- Leads to: `scene.interpretation-concept-introduction`
- Contrasts with: `scene.foundations-mastery-failure`
- Rules in effect: `rule.prerequisite-gate`
