```json
{
  "id": "location.lesson-module",
  "type": "location",
  "version": "1.0",
  "status": "active",
  "owned_by": "curriculum-unit",
  "spine_function": "departure",
  "tags": ["curriculum-unit"],
  "connections": {
    "leads_to": ["location.assessment-space"],
    "characters_who_visit": ["character.novice-learner"],
    "objects_present": ["object.concept-lesson", "object.practice-exercise"],
    "rules_in_effect": ["rule.prerequisite-gate"]
  }
}
```

# Location: Lesson Module

## What This Place Is

The self-paced online environment where instructional content is delivered. It is the learner's workspace — a place to read, watch, and work through examples at their own pace with no audience. It is the departure point in every lesson's Proppian arc: the learner arrives here still outside the product's value delivery, and leaves either toward the assessment or back to remediation.

## The Atmosphere

Quiet and low-stakes — by design. Nothing is timed. There is no visible score. The learner knows they are in a preparation space, not an evaluation space. This atmosphere is the module's promise: you can be wrong here without consequence. The practice exercises give feedback without judgment. The learner controls the pace.

The risk of this atmosphere is passivity. A learner who is too comfortable here may disengage — clicking through without absorbing, completing without learning. The module must be designed to resist passive completion: it asks questions, requires responses, frames the content as a tool rather than a performance.

## What Is Present Here

The instructional content for a single lesson — explanation, framing, examples, worked demonstrations. The practice exercise, which surfaces gaps before the formal assessment. Navigation between sections of the lesson. A "Mark as Complete" confirmation before the assessment becomes available.

## How You Arrive

From the curriculum sidebar on selecting a lesson. For Lesson 1, no preconditions — the learner arrives as soon as they start the curriculum. For Lesson 2, only after a mastery-demonstrated verdict from Lesson 1. For the remediation module, only after a mastery-failed verdict — the learner is routed here rather than navigating voluntarily.

## How You Leave

Toward `location.assessment-space` — the learner marks the lesson content as complete and the mastery check becomes available. The module does not push the learner to the assessment; the learner initiates. A learner may also exit the browser and return later; progress is preserved at their last confirmed section.

## Connections

- Leads to: `location.assessment-space`
- Characters who visit: `character.novice-learner`
- Objects present: `object.concept-lesson`, `object.practice-exercise`
- Rules in effect: `rule.prerequisite-gate`
