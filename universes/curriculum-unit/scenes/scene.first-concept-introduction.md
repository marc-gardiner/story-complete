```json
{
  "id": "scene.first-concept-introduction",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "primary_character": "character.novice-learner",
  "location": "location.lesson-module",
  "object": "object.concept-lesson",
  "scene_type": "threshold",
  "owned_by": "curriculum-unit",
  "tags": ["curriculum-unit", "happy-path"],
  "pass_threshold": 0.85,
  "prominence": "major",
  "world_change": [
    {
      "id": "lesson-1-started",
      "description": "The learner has entered Lesson 1 — the curriculum is now in progress and a mastery verdict is owed",
      "outcome_type": "state-change"
    },
    {
      "id": "concept-introduced",
      "description": "The learner has encountered the definition and framing of data — what it is, what forms it takes, and why it is used to make decisions",
      "outcome_type": "state-change"
    }
  ],
  "character_state": {
    "emotional": "anxious",
    "expectation": "the material will be too technical to follow without a maths background",
    "fear": "falling behind in the first lesson and not being able to recover"
  },
  "character_state_after": {
    "emotional": "curious",
    "shift": "the framing was concrete and practical — no equations, no jargon; the learner now wants to know what comes next"
  },
  "expected_outcomes": [
    {
      "id": "scene.first-concept-introduction/o1",
      "outcome": "outcome: The learner can articulate what data is in their own words without using technical vocabulary severity: blocking"
    },
    {
      "id": "scene.first-concept-introduction/o2",
      "outcome": "outcome: The learner can identify at least one example of data from their own professional context severity: blocking"
    },
    {
      "id": "scene.first-concept-introduction/o3",
      "outcome": "outcome: The concept is presented using examples from non-technical domains — the learner does not require software familiarity to follow severity: blocking"
    },
    {
      "id": "scene.first-concept-introduction/o4",
      "outcome": "outcome: The module names the concept (observation, record, attribute) before asking the learner to use the vocabulary severity: warning"
    }
  ],
  "connections": {
    "leads_to": ["scene.foundations-practice"],
    "rules_in_effect": ["rule.prerequisite-gate"]
  }
}
```

# Scene: First Concept Introduction

## Setup

You have just enrolled in a data literacy curriculum at your employer's recommendation. You have been told the first lesson covers "what data is" — a phrase you find both obvious and somehow threatening. You open the module with the expectation that it will either be condescending or immediately incomprehensible. You have no maths background and no prior experience with data analysis. You have heard the word "data-driven" enough times in meetings to feel embarrassed not knowing what it actually means.

## The Interaction

The lesson opens not with a definition but with a question: "What did you eat for breakfast today?" The module frames your answer — toast, coffee, nothing — as data. It extends this: the time you sat down, whether you were alone, how long it took. It names these things: observations, attributes, records. It shows three small examples from domains that are clearly not software: a nurse tracking patient temperature, a coach counting sprint times, a baker noting which loaves sold first. The concept lands sideways — data is not a technology thing. It is an observation that has been written down and given a name.

The module ends the concept section with a summary card: data is a record of something that happened, structured so that multiple records can be compared. You read it twice.

## Expected Outcomes

- outcome: The learner can articulate what data is in their own words without using technical vocabulary
  severity: blocking
- outcome: The learner can identify at least one example of data from their own professional context
  severity: blocking
- outcome: The concept is presented using examples from non-technical domains — the learner does not require software familiarity to follow
  severity: blocking
- outcome: The module names the concept (observation, record, attribute) before asking the learner to use the vocabulary
  severity: warning

## When It Goes Wrong

**The learner disengages during the framing.** The opening question feels trivial — the learner clicks past it without engaging. The concept section then introduces vocabulary (attribute, record) without the grounding that framing provides. The learner reaches the summary card unable to connect the terms to anything concrete. They complete the module but cannot explain what they read.

**The examples use unfamiliar professional contexts.** All three examples come from domains the learner does not recognise — a genomics researcher, a logistics dispatcher, a quantitative trader. The learner cannot map any example to their own experience and finishes the lesson with a surface understanding only.

## World Change

The learner has crossed the threshold — the curriculum has begun and the concept of data has been introduced in a form the learner can hold. The practice exercise is now available. The mastery check is not yet reachable; the prerequisite gate requires the practice to be completed first.

## Connections

- Leads to: `scene.foundations-practice`
- Rules in effect: `rule.prerequisite-gate`
