```json
{
  "id": "scene.remediation-cycle",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "primary_character": "character.novice-learner",
  "location": "location.lesson-module",
  "object": "object.concept-lesson",
  "scene_type": "threshold",
  "owned_by": "curriculum-unit",
  "tags": ["curriculum-unit", "recovery"],
  "pass_threshold": 0.85,
  "prominence": "major",
  "preconditions": [
    "character holds a mastery-failed verdict from the Lesson 1 mastery check (governed by story.lesson-remediation entry_conditions)"
  ],
  "world_change": [
    {
      "id": "remediation-complete",
      "description": "The learner has completed at least one remediation cycle — the mastery check is now available for re-attempt",
      "outcome_type": "state-change"
    }
  ],
  "character_state": {
    "emotional": "disappointed",
    "expectation": "the remediation module will repeat the same content that did not work the first time",
    "fear": "failing the mastery check a second time and having no further path forward"
  },
  "character_state_after": {
    "emotional": "hopeful",
    "shift": "the remediation module approached the concept from a different angle — a new example clicked where the original framing did not; the learner now has two ways to hold the idea"
  },
  "expected_outcomes": [
    {
      "id": "scene.remediation-cycle/o1",
      "outcome": "outcome: The remediation module presents the concept through a different framing than the original lesson — not a replay severity: blocking"
    },
    {
      "id": "scene.remediation-cycle/o2",
      "outcome": "outcome: The mastery check re-attempt is not available until the learner has completed the remediation module severity: blocking"
    },
    {
      "id": "scene.remediation-cycle/o3",
      "outcome": "outcome: The remediation module includes worked examples that model the type of reasoning the mastery check requires severity: blocking"
    },
    {
      "id": "scene.remediation-cycle/o4",
      "outcome": "outcome: The learner can see how many re-attempts remain before the remediation path is exhausted severity: warning"
    }
  ],
  "connections": {
    "follows_from": ["scene.foundations-mastery-failure"],
    "leads_to": ["scene.remediation-reassessment"],
    "rules_in_effect": ["rule.remediation-required", "rule.prerequisite-gate"]
  }
}
```

# Scene: Remediation Cycle

## Setup

You have just received the Lesson 1 fail verdict. You are disappointed but not surprised — you knew the understanding was fragile. The remediation module has appeared below the result. The mastery check re-attempt button is greyed out with a tooltip: "Complete the remediation module before trying again." You open the remediation module. You expect to see the same lesson content you already struggled through. You are not sure re-reading it will change anything.

## The Interaction

The remediation module does not replay the original lesson. It opens with a brief acknowledgement: "Let's come at this from a different angle." It introduces the same concept — data as a record of something that happened — through a different lens. Where Lesson 1 used external workplace examples, the remediation uses the learner's own day: the route they take to work, whether they left on time, the traffic they encountered. It builds the same three vocabulary terms (observation, record, attribute) through a scenario the learner inhabits rather than observes.

At the end of the remediation content, the module presents two worked examples that mirror the structure of the mastery check questions — not the same questions, but the same type. The learner sees the concept applied to scenarios before being asked to apply it themselves. The mastery check re-attempt button activates when the learner confirms they have completed the module.

## Expected Outcomes

- outcome: The remediation module presents the concept through a different framing than the original lesson — not a replay
  severity: blocking
- outcome: The mastery check re-attempt is not available until the learner has completed the remediation module
  severity: blocking
- outcome: The remediation module includes worked examples that model the type of reasoning the mastery check requires
  severity: blocking
- outcome: The learner can see how many re-attempts remain before the remediation path is exhausted
  severity: warning

## When It Goes Wrong

**The remediation module is identical to the original lesson.** The learner opens it and immediately recognises the content. They click through without reading, confirm completion, and attempt the mastery check again with the same fragile understanding. The remediation has consumed a cycle without producing any learning. This is a content design failure, not a system failure — the invariant is that remediation must present the concept differently.

**The learner abandons the remediation module partway through.** The learner closes the module after reading the first section. The mastery check re-attempt button remains locked. When the learner returns, the remediation module resumes from their last position. Progress is not lost.

## World Change

The learner has completed a remediation cycle. The mastery check re-attempt is now available — `scene.remediation-reassessment` is reachable. The remediation-complete outcome is on record. The learner holds the concept from two distinct angles.

## Connections

- Follows from: `scene.foundations-mastery-failure`
- Leads to: `scene.remediation-reassessment`
- Rules in effect: `rule.remediation-required`, `rule.prerequisite-gate`
