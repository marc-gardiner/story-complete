```json
{
  "id": "scene.interpretation-concept-introduction",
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
  "preconditions": [
    "character holds a mastery-demonstrated verdict from the Lesson 1 mastery check (governed by story.data-interpretation-lesson entry_conditions)"
  ],
  "world_change": [
    {
      "id": "lesson-2-started",
      "description": "The learner has entered Lesson 2 — the prerequisite chain has advanced and a second mastery verdict is now owed",
      "outcome_type": "state-change"
    },
    {
      "id": "interpretation-concept-introduced",
      "description": "The learner has encountered the concept of data interpretation — how to read patterns in a dataset and draw a defensible conclusion from them",
      "outcome_type": "state-change"
    }
  ],
  "character_state": {
    "emotional": "hopeful",
    "expectation": "Lesson 2 will build directly on Lesson 1 — the foundation should make this accessible",
    "fear": "the difficulty will jump and the Lesson 1 understanding won't transfer"
  },
  "character_state_after": {
    "emotional": "interested",
    "shift": "the connection to Lesson 1 is explicit and immediate — the learner can see how observation (Lesson 1) becomes the input to interpretation (Lesson 2); the concept feels within reach"
  },
  "expected_outcomes": [
    {
      "id": "scene.interpretation-concept-introduction/o1",
      "outcome": "outcome: Lesson 2 is only reachable after a mastery-demonstrated verdict from Lesson 1 — the prerequisite gate is enforced severity: blocking"
    },
    {
      "id": "scene.interpretation-concept-introduction/o2",
      "outcome": "outcome: The lesson explicitly references Lesson 1 content and builds on it — the learner does not feel they are starting over severity: blocking"
    },
    {
      "id": "scene.interpretation-concept-introduction/o3",
      "outcome": "outcome: The interpretation concept is introduced through the same concrete examples used in Lesson 1 — continuity is maintained severity: blocking"
    },
    {
      "id": "scene.interpretation-concept-introduction/o4",
      "outcome": "outcome: The learner can articulate the difference between having data and interpreting it severity: warning"
    }
  ],
  "connections": {
    "follows_from": ["scene.foundations-mastery-check"],
    "leads_to": ["scene.interpretation-mastery-check"],
    "rules_in_effect": ["rule.prerequisite-gate"]
  }
}
```

# Scene: Interpretation Concept Introduction

## Setup

You have just received the Lesson 1 passing verdict. The Lesson 2 tile in the curriculum sidebar has unlocked — the lock icon is gone, replaced by a "Start" button. You click through. You arrive at the Lesson 2 module with a clear sense that what you learned about data — observations written down and given names — must connect to this new topic in a direct way. You feel prepared, or at least prepared enough.

## The Interaction

Lesson 2 opens by referencing Lesson 1 explicitly: "In Lesson 1, you learned that data is a record of something that happened. In this lesson, you will use those records to ask: what does this mean?" The module introduces interpretation as the practice of comparing records to find patterns and draw conclusions. It uses the same domains from Lesson 1 — the nurse, the coach, the baker — and shows what each of them would ask once they had their records: which patients ran the highest temperatures on which days? Which sprint times improved? Which loaves sold first on which days of the week?

The concept section introduces three actions: compare, look for patterns, and ask "so what?" It deliberately avoids statistical vocabulary. By the end of the concept section, the learner has seen what interpretation looks like in practice — a question asked of a dataset and a defensible answer drawn from the observations.

## Expected Outcomes

- outcome: Lesson 2 is only reachable after a mastery-demonstrated verdict from Lesson 1 — the prerequisite gate is enforced
  severity: blocking
- outcome: The lesson explicitly references Lesson 1 content and builds on it — the learner does not feel they are starting over
  severity: blocking
- outcome: The interpretation concept is introduced through the same concrete examples used in Lesson 1 — continuity is maintained
  severity: blocking
- outcome: The learner can articulate the difference between having data and interpreting it
  severity: warning

## When It Goes Wrong

**The lesson opens without referencing Lesson 1.** The module treats interpretation as a standalone concept with new examples and new framing. The learner cannot connect the new material to what they already know. The Lesson 1 foundation is wasted — the curriculum does not accumulate.

**The learner's Lesson 1 knowledge has decayed before they reach Lesson 2.** The learner passed Lesson 1 two weeks ago and did not return to the curriculum until now. The Lesson 2 framing assumes active Lesson 1 recall that is no longer available. The module should detect the elapsed time and offer a brief Lesson 1 recap before proceeding.

## World Change

The learner has crossed into Lesson 2 with a foundation in place. The interpretation concept has been introduced in terms that connect to the data concept from Lesson 1. The mastery check for Lesson 2 is now available.

## Connections

- Follows from: `scene.foundations-mastery-check`
- Leads to: `scene.interpretation-mastery-check`
- Rules in effect: `rule.prerequisite-gate`
