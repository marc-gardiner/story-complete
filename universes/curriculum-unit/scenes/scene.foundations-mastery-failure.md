```json
{
  "id": "scene.foundations-mastery-failure",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "primary_character": "character.novice-learner",
  "location": "location.assessment-space",
  "object": "object.mastery-check",
  "scene_type": ["resolution", "adversarial"],
  "owned_by": "curriculum-unit",
  "tags": ["curriculum-unit", "adversarial"],
  "pass_threshold": 0.75,
  "prominence": "major",
  "preconditions": [
    "character has completed the Lesson 1 practice exercise (scene.foundations-practice outcome: exercise-completed)"
  ],
  "world_change": [
    {
      "id": "mastery-failed",
      "description": "The learner scored below the pass threshold — Lesson 1 mastery is not on record and Lesson 2 remains locked",
      "outcome_type": "verification"
    },
    {
      "id": "lesson-2-locked",
      "description": "The prerequisite gate holds — Lesson 2 is explicitly unavailable until a passing mastery verdict is recorded",
      "outcome_type": "state-change"
    }
  ],
  "character_state": {
    "emotional": "anxious",
    "expectation": "the questions will expose gaps the practice exercise did not reveal",
    "fear": "confirming that the material is beyond them and the gap is too large to close"
  },
  "character_state_after": {
    "emotional": "disappointed",
    "shift": "the score confirmed the fear — the concept did not hold under assessment conditions; Lesson 2 is locked and the learner must return to the material"
  },
  "expected_outcomes": [
    {
      "id": "scene.foundations-mastery-failure/o1",
      "outcome": "outcome: A failing score (below pass threshold) does not unlock Lesson 2 — the prerequisite gate holds severity: blocking"
    },
    {
      "id": "scene.foundations-mastery-failure/o2",
      "outcome": "outcome: The learner is shown their score and the pass threshold — the gap is explicit, not hidden severity: blocking"
    },
    {
      "id": "scene.foundations-mastery-failure/o3",
      "outcome": "outcome: The remediation path is surfaced immediately on the fail verdict — the learner is not left without a next step severity: blocking"
    },
    {
      "id": "scene.foundations-mastery-failure/o4",
      "outcome": "outcome: Lesson 2 remains visually locked in the sidebar — the unavailability is confirmed, not implied severity: blocking"
    },
    {
      "id": "scene.foundations-mastery-failure/o5",
      "outcome": "outcome: The failure is recorded in the learner's progress record with a timestamp severity: warning"
    }
  ],
  "connections": {
    "follows_from": ["scene.foundations-practice"],
    "leads_to": ["scene.remediation-cycle"],
    "contrasts_with": ["scene.foundations-mastery-check"],
    "rules_in_effect": ["rule.prerequisite-gate", "rule.remediation-required"]
  }
}
```

# Scene: Foundations Mastery Failure

## Setup

You have completed the Lesson 1 practice exercise. You found it harder than expected — you got several questions wrong in the practice and the feedback helped, but you are not certain the understanding is solid. You open the mastery check knowing the result will be recorded. The questions look familiar in structure but harder in content than the practice exercise. You work through them carefully.

## The Interaction

The check presents five scenario-based questions. The learner works through them and submits. The system scores the check and renders the result: two of five correct — 40% — against a pass threshold of 75%. A red badge appears next to Lesson 1 in the sidebar. The score is displayed alongside the threshold so the gap is visible. The Lesson 2 tile in the curriculum sidebar remains greyed out with a lock icon and a tooltip: "Complete Lesson 1 to unlock." Below the result, a message appears: "You'll need to review the material before trying again. A remediation module is available." The remediation path opens.

## Expected Outcomes

- outcome: A failing score (below pass threshold) does not unlock Lesson 2 — the prerequisite gate holds
  severity: blocking
- outcome: The learner is shown their score and the pass threshold — the gap is explicit, not hidden
  severity: blocking
- outcome: The remediation path is surfaced immediately on the fail verdict — the learner is not left without a next step
  severity: blocking
- outcome: Lesson 2 remains visually locked in the sidebar — the unavailability is confirmed, not implied
  severity: blocking
- outcome: The failure is recorded in the learner's progress record with a timestamp
  severity: warning

## When It Goes Wrong

**The learner attempts to navigate directly to Lesson 2 after failing.** The learner uses the browser back button or manipulates the URL to access the Lesson 2 module directly. The system detects the missing mastery-demonstrated prerequisite and redirects to the Lesson 1 result page with the gate message. No Lesson 2 content is rendered.

**The learner receives a fail verdict on a submission error.** A network issue corrupts the submission — the system receives partial data and scores it as a fail. The learner sees the fail verdict but did not actually complete the check. The system must provide a "re-attempt without consuming a remediation cycle" path when a submission error is detected.

## World Change

Lesson 1 remains incomplete. The prerequisite gate is explicitly active — Lesson 2 is locked. The remediation path is open: `scene.remediation-cycle` is now reachable. The learner holds a mastery-failed verdict in their progress record.

## Connections

- Follows from: `scene.foundations-practice`
- Leads to: `scene.remediation-cycle`
- Contrasts with: `scene.foundations-mastery-check`
- Rules in effect: `rule.prerequisite-gate`, `rule.remediation-required`
