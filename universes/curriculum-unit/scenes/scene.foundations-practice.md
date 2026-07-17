```json
{
  "id": "scene.foundations-practice",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "primary_character": "character.novice-learner",
  "location": "location.lesson-module",
  "object": "object.practice-exercise",
  "scene_type": "standard",
  "owned_by": "curriculum-unit",
  "tags": ["curriculum-unit"],
  "pass_threshold": 0.80,
  "prominence": "moderate",
  "preconditions": [
    { "source": "scene.first-concept-introduction", "outcome": "concept-introduced" }
  ],
  "world_change": [
    {
      "id": "exercise-completed",
      "description": "The learner has worked through the Lesson 1 practice exercise and received feedback — the mastery check is now available",
      "outcome_type": "state-change"
    }
  ],
  "character_state": {
    "emotional": "interested",
    "expectation": "the practice will feel like a recap of what was just explained",
    "fear": "discovering that the concept did not land as well as it felt"
  },
  "character_state_after": {
    "emotional": "hopeful",
    "shift": "the feedback on wrong answers explained the reasoning rather than just correcting — the learner now holds the concept more firmly than before the practice"
  },
  "expected_outcomes": [
    {
      "id": "scene.foundations-practice/o1",
      "outcome": "outcome: The practice presents scenarios that require applying the concept, not paraphrasing the lesson severity: blocking"
    },
    {
      "id": "scene.foundations-practice/o2",
      "outcome": "outcome: Feedback on incorrect answers explains the reasoning — it does not simply provide the correct answer severity: blocking"
    },
    {
      "id": "scene.foundations-practice/o3",
      "outcome": "outcome: Completing the practice unlocks the mastery check regardless of practice score — the practice is preparation, not a gate severity: blocking"
    },
    {
      "id": "scene.foundations-practice/o4",
      "outcome": "outcome: The learner finishes the practice with a clearer understanding of the distinction between observation, record, and comparison severity: warning"
    }
  ],
  "connections": {
    "follows_from": ["scene.first-concept-introduction"],
    "leads_to": ["scene.foundations-mastery-check", "scene.foundations-mastery-failure"],
    "rules_in_effect": ["rule.prerequisite-gate"]
  }
}
```

# Scene: Foundations Practice

## Setup

You have finished the Lesson 1 concept section. The core idea — data as a record of something that happened, structured so that multiple records can be compared — has landed. You open the practice exercise. It presents three short scenarios and asks questions about each. You know this is practice, not the real check — wrong answers here have no consequences beyond feedback. You feel ready, or close to it.

## The Interaction

The practice presents three workplace scenarios: a team lead noting who attended each stand-up, a customer success manager logging time-to-resolution for each ticket, a recruiter tracking how long each role stayed open. For each scenario, the learner is asked to identify: what is the observation, what is the record, and what comparison could be drawn from a set of these records.

The learner answers each question. On submission, the practice gives immediate feedback on each answer — not just correct or incorrect, but a brief explanation of why the correct answer is right in that context. A question the learner got wrong produces a response like: "The observation is the moment something is noted. The record is what gets written down. You identified the record but answered with the comparison — here's the difference." The learner sees all three feedbacks, adjusts their understanding, and marks the practice complete.

## Expected Outcomes

- outcome: The practice presents scenarios that require applying the concept, not paraphrasing the lesson
  severity: blocking
- outcome: Feedback on incorrect answers explains the reasoning — it does not simply provide the correct answer
  severity: blocking
- outcome: Completing the practice unlocks the mastery check regardless of practice score — the practice is preparation, not a gate
  severity: blocking
- outcome: The learner finishes the practice with a clearer understanding of the distinction between observation, record, and comparison
  severity: warning

## When It Goes Wrong

**The learner completes the practice without engaging.** They click through without reading the feedback, mark it complete, and proceed to the mastery check with the same understanding they had after the concept section. The practice produced exercise-completed but no revised understanding. This is the most common failure mode — the exercise is a gate on the check, not a gate on comprehension.

**The practice feedback contradicts the concept section framing.** The concept section used one vocabulary (observation, record, attribute) but the practice feedback uses different terms (data point, entry, dimension). The learner cannot connect the feedback to what they learned and feels confused rather than corrected.

## World Change

The learner has completed the practice and received feedback. The mastery check is now available — both `scene.foundations-mastery-check` and `scene.foundations-mastery-failure` are reachable. The learner holds a revised understanding of the concept, shaped by whatever corrections the practice feedback provided.

## Connections

- Follows from: `scene.first-concept-introduction`
- Leads to: `scene.foundations-mastery-check`, `scene.foundations-mastery-failure`
- Rules in effect: `rule.prerequisite-gate`
