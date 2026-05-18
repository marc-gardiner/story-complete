```json
{
  "id": "location.assessment-space",
  "type": "location",
  "version": "1.0",
  "status": "active",
  "owned_by": "curriculum-unit",
  "spine_function": "acquisition",
  "tags": ["curriculum-unit"],
  "connections": {
    "reached_from": ["location.lesson-module"],
    "leads_to": ["location.lesson-module"],
    "characters_who_visit": ["character.novice-learner"],
    "objects_present": ["object.mastery-check"],
    "rules_in_effect": ["rule.prerequisite-gate", "rule.remediation-required"]
  }
}
```

# Location: Assessment Space

## What This Place Is

The structured evaluation environment where the learner's understanding is tested and a formal verdict is rendered. This is the acquisition point in the Proppian arc: the product delivers its primary output here — a mastery verdict that either confirms the learner's progress or redirects them. Unlike the lesson module, this space is high-stakes and timed in the learner's mind, even when no timer is visible.

## The Atmosphere

Focused and slightly exposed. The learner knows they are being evaluated. The low-stakes atmosphere of the lesson module is gone — a score will be recorded, a gate will open or stay closed. This shift in register is intentional: the assessment space must feel different from the preparation space, or the distinction between practicing and being evaluated collapses.

The design imperative: clarity over comfort. The learner must be able to see exactly where they stand — their score, the threshold, the gap if they failed. Ambiguity in this location is a design failure. "You didn't quite make it" is not a verdict.

## What Is Present Here

The mastery check — scenario-based questions that require applying the concept, not recalling the lesson's wording. A submission action. A verdict display: score, threshold, pass/fail badge. On pass: a prompt to proceed to the next lesson. On fail: the score gap and a direct link to the remediation module. The re-attempt button, locked until remediation is complete.

## How You Arrive

From the lesson module, after the learner marks lesson content as complete. For re-attempts, from the remediation module after the learner confirms completion. The learner cannot arrive at the assessment space for Lesson 2 without a mastery-demonstrated verdict from the Lesson 1 assessment — the prerequisite gate is enforced at the location level, not just the scene level.

## How You Leave

On a passing verdict: toward the next lesson module (Lesson 2) or out of the curriculum if it was the final lesson. On a failing verdict: toward the lesson module via the remediation path. The learner cannot remain in the assessment space — the verdict is rendered and the next step is always explicit.

## Connections

- Reached from: `location.lesson-module`
- Leads to: `location.lesson-module` (via remediation or next lesson)
- Characters who visit: `character.novice-learner`
- Objects present: `object.mastery-check`
- Rules in effect: `rule.prerequisite-gate`, `rule.remediation-required`
