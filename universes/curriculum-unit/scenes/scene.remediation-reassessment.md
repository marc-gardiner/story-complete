```json
{
  "id": "scene.remediation-reassessment",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "primary_character": "character.novice-learner",
  "location": "location.assessment-space",
  "object": "object.mastery-check",
  "scene_type": ["resolution", "adversarial", "happy-path"],
  "owned_by": "curriculum-unit",
  "tags": ["curriculum-unit", "recovery"],
  "pass_threshold": 0.75,
  "prominence": "major",
  "preconditions": [
    { "source": "scene.remediation-cycle", "outcome": "remediation-complete" }
  ],
  "world_change": [
    {
      "id": "remediation-mastery-demonstrated",
      "description": "The learner passed the re-attempt after remediation — Lesson 1 mastery is on record and Lesson 2 is now unlocked",
      "outcome_type": "verification"
    },
    {
      "id": "remediation-mastery-failed",
      "description": "The learner failed the re-attempt after remediation — the standard automated path is exhausted; human intervention is required",
      "outcome_type": "verification"
    }
  ],
  "character_state": {
    "emotional": "hopeful",
    "expectation": "the remediation module provided a new angle that will make this attempt different from the first",
    "fear": "that the second failure will confirm the gap is permanent, not just temporary"
  },
  "character_state_after": {
    "emotional": "confident",
    "shift": "the second attempt succeeded — the remediation worked; the learner now holds the concept from two distinct angles and the Lesson 2 gate is open"
  },
  "expected_outcomes": [
    {
      "id": "scene.remediation-reassessment/o1",
      "outcome": "outcome: The re-attempt check uses different scenarios than the first attempt — the learner is not re-taking the same test severity: blocking"
    },
    {
      "id": "scene.remediation-reassessment/o2",
      "outcome": "outcome: A passing re-attempt verdict unlocks Lesson 2 on the same terms as a first-attempt pass severity: blocking"
    },
    {
      "id": "scene.remediation-reassessment/o3",
      "outcome": "outcome: The re-attempt is only available after remediation-complete is on record severity: blocking"
    },
    {
      "id": "scene.remediation-reassessment/o4",
      "outcome": "outcome: A second fail renders the score and gap clearly and surfaces the human escalation path severity: blocking"
    },
    {
      "id": "scene.remediation-reassessment/o5",
      "outcome": "outcome: The learner's progress record notes that remediation occurred, but the mastery verdict visible to downstream systems is identical to a first-attempt pass severity: warning"
    }
  ],
  "connections": {
    "follows_from": ["scene.remediation-cycle"],
    "leads_to": ["scene.interpretation-concept-introduction"],
    "rules_in_effect": ["rule.prerequisite-gate", "rule.remediation-required"]
  }
}
```

# Scene: Remediation Reassessment

## Setup

You have completed the remediation module. The concept was reframed — a different set of examples, a different entry point, the same core idea approached from a direction that clicked where the original framing did not. The mastery check re-attempt button is now active. You open the check. The questions are new — not the same ones from the first attempt — but the same type. You feel more prepared than you did the first time. You sit down to try again.

## The Interaction

The re-attempt presents a new set of five scenario-based questions, structurally similar to the first attempt but using different contexts. The learner works through them. On submission, the system scores the check. If the result is a passing score — three or more correct, above the 75% threshold — the same pass flow as the first-attempt check runs: a green badge, lesson-complete recorded, and Lesson 2 unlocked. The remediation cycle is noted in the progress record, but the outcome visible to the learner and any downstream system is mastery-demonstrated — not "passed after remediation."

If the result is a failing score, the automated path is exhausted. The system renders the score and the gap, and a message appears: "We recommend speaking to a facilitator before your next attempt." The self-service remediation path is no longer offered automatically.

## Expected Outcomes

- outcome: The re-attempt check uses different scenarios than the first attempt — the learner is not re-taking the same test
  severity: blocking
- outcome: A passing re-attempt verdict unlocks Lesson 2 on the same terms as a first-attempt pass
  severity: blocking
- outcome: The re-attempt is only available after remediation-complete is on record
  severity: blocking
- outcome: A second fail renders the score and gap clearly and surfaces the human escalation path
  severity: blocking
- outcome: The learner's progress record notes that remediation occurred, but the mastery verdict visible to downstream systems is identical to a first-attempt pass
  severity: warning

## When It Goes Wrong

**The learner passes the re-attempt by guessing.** The second attempt uses different scenarios, but the learner's revised understanding is still fragile. They get three correct by elimination, not by applying the concept. The mastery verdict is technically valid; the understanding is not. This is the same failure mode as the first-attempt check — an assessment design issue, not a system failure.

**The second attempt fails, leaving the learner without a path.** The automated curriculum has reached its limit. The learner has completed one remediation cycle, re-attempted, and failed. The system's response — "speak to a facilitator" — must be actionable: a name, a booking link, or a direct contact, not just a suggestion.

## World Change

The learner has a final verdict from the remediation path. On pass: mastery-demonstrated is on record, Lesson 2 is unlocked, and the learner continues. On fail: the automated remediation path is exhausted and human intervention is required before another attempt. The curriculum is not infinite — the boundary of self-service learning is explicit.

## Connections

- Follows from: `scene.remediation-cycle`
- Leads to: `scene.interpretation-concept-introduction` (if passing)
- Rules in effect: `rule.prerequisite-gate`, `rule.remediation-required`
