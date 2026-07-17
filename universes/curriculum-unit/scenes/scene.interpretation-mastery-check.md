```json
{
  "id": "scene.interpretation-mastery-check",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "primary_character": "character.novice-learner",
  "location": "location.assessment-space",
  "object": "object.mastery-check",
  "scene_type": ["resolution", "adversarial", "happy-path"],
  "owned_by": "curriculum-unit",
  "tags": ["curriculum-unit", "happy-path", "adversarial"],
  "pass_threshold": 0.85,
  "prominence": "major",
  "preconditions": [
    { "source": "scene.interpretation-concept-introduction", "outcome": "lesson-2-started" }
  ],
  "world_change": [
    {
      "id": "unit-complete",
      "description": "The learner has passed the Lesson 2 mastery check — the curriculum unit is complete and a unit-complete verdict is recorded",
      "outcome_type": "verification"
    },
    {
      "id": "unit-mastery-failed",
      "description": "The learner scored below the Lesson 2 pass threshold — the unit is incomplete and remediation is required before re-attempt",
      "outcome_type": "verification"
    }
  ],
  "character_state": {
    "emotional": "anxious",
    "expectation": "the check will test whether Lesson 2 actually built on Lesson 1 or just introduced new vocabulary",
    "fear": "having passed Lesson 1 and reached the final check, only to fail at the last gate"
  },
  "character_state_after": {
    "emotional": "proud",
    "shift": "the unit is complete — the journey from knowing nothing about data to holding a verified understanding of both data concepts and interpretation is a real change, not a certificate"
  },
  "expected_outcomes": [
    {
      "id": "scene.interpretation-mastery-check/o1",
      "outcome": "outcome: A passing score renders a unit-complete verdict and updates the learner's progress record severity: blocking"
    },
    {
      "id": "scene.interpretation-mastery-check/o2",
      "outcome": "outcome: The check questions require applying the interpretation concept — not recalling the lesson's exact examples severity: blocking"
    },
    {
      "id": "scene.interpretation-mastery-check/o3",
      "outcome": "outcome: The verdict — score, threshold, pass/fail — is unambiguous and immediately visible severity: blocking"
    },
    {
      "id": "scene.interpretation-mastery-check/o4",
      "outcome": "outcome: A failing verdict opens the Lesson 2 remediation path; the same remediation-required rule applies as in Lesson 1 severity: blocking"
    },
    {
      "id": "scene.interpretation-mastery-check/o5",
      "outcome": "outcome: The completion summary names the specific skills the learner now holds — not just \"unit complete\" severity: warning"
    }
  ],
  "connections": {
    "follows_from": ["scene.interpretation-concept-introduction"],
    "rules_in_effect": ["rule.prerequisite-gate", "rule.remediation-required"]
  }
}
```

# Scene: Interpretation Mastery Check

## Setup

You have completed the Lesson 2 concept section. The interpretation concept — compare records, look for patterns, ask "so what?" — has connected clearly to what you learned about data in Lesson 1. The mastery check is now available. This is the final gate in the curriculum unit. You open it knowing that a passing score means the unit is complete. The questions are new — you have not seen these scenarios before — but the underlying concept is the same one you have been working with for two lessons.

## The Interaction

The check presents five scenarios, each requiring the learner to interpret a small dataset. The scenarios are brief and concrete: a project manager's weekly task completion rates, a sales team's response times across three quarters, a customer's support ticket history. For each, the learner is asked to identify the pattern, state a defensible conclusion, and note one question the data cannot answer.

The learner submits. The system scores the check. A passing verdict — four of five correct, 80%, above the 75% threshold — renders a green completion badge on both the Lesson 2 tile and the curriculum unit card. The learner's progress record marks the unit complete with a timestamp. A summary card appears: "You've completed the Data Literacy unit. You can now identify data, read patterns, and draw defensible conclusions."

## Expected Outcomes

- outcome: A passing score renders a unit-complete verdict and updates the learner's progress record
  severity: blocking
- outcome: The check questions require applying the interpretation concept — not recalling the lesson's exact examples
  severity: blocking
- outcome: The verdict — score, threshold, pass/fail — is unambiguous and immediately visible
  severity: blocking
- outcome: A failing verdict opens the Lesson 2 remediation path; the same remediation-required rule applies as in Lesson 1
  severity: blocking
- outcome: The completion summary names the specific skills the learner now holds — not just "unit complete"
  severity: warning

## When It Goes Wrong

**The learner passes but cannot apply the skills outside the curriculum.** The check scenarios are too close to the lesson examples — the learner pattern-matched rather than interpreted. The unit-complete verdict is on record but the skills are not portable. This is an assessment design failure: the check must use contexts the learner has not seen before.

**The learner fails the Lesson 2 mastery check after passing Lesson 1.** This is the most instructive failure mode in the universe: a learner who held Lesson 1 well enough to advance found that Lesson 2 required a qualitative jump the concept section did not scaffold. The prerequisite was necessary but not sufficient.

## World Change

The curriculum unit has a final verdict. On pass: the learner holds unit-complete — a recorded, timestamped confirmation that both lessons were mastered. On fail: the Lesson 2 remediation path opens; the learner must return to the lesson module before re-attempting.

## Connections

- Follows from: `scene.interpretation-concept-introduction`
- Rules in effect: `rule.prerequisite-gate`, `rule.remediation-required`
