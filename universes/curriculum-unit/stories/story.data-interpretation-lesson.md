```json
{
  "id": "story.data-interpretation-lesson",
  "type": "story",
  "version": "1.0",
  "status": "draft",
  "character": "character.novice-learner",
  "story_type": "core-journey",
  "owned_by": "curriculum-unit",
  "entry_conditions": [
    { "source": "scene.foundations-mastery-check", "outcome": "mastery-demonstrated" }
  ],
  "scenes": [
    "scene.interpretation-concept-introduction",
    "scene.interpretation-mastery-check"
  ],
  "world_effects": [
    "character has engaged with Lesson 2 content",
    "character has completed the full curriculum unit (if mastery-demonstrated) or requires remediation (if mastery-failed)"
  ],
  "emotional_arc": [
    {
      "scene": "scene.interpretation-concept-introduction",
      "beat": "foundation recognized — the learner arrives with Lesson 1 knowledge intact and sees it applied immediately; hope becomes active interest"
    },
    {
      "scene": "scene.interpretation-mastery-check",
      "beat": "unit complete — the final verdict closes the loop; the learner either exits with a credential or discovers the understanding did not transfer"
    }
  ],
  "tags": ["curriculum-unit"],
  "connections": {
    "follows_from": ["story.data-foundations-lesson"]
  }
}
```

# Story: Data Interpretation Lesson

## The Journey

The learner arrives at Lesson 2 carrying a demonstrated mastery of Lesson 1. The prerequisite gate has confirmed the foundation is in place. Lesson 2 introduces data interpretation — the practice of comparing records, finding patterns, and drawing a defensible conclusion. The lesson explicitly builds on Lesson 1's framing and examples rather than starting over. The learner then sits the Lesson 2 mastery check — the final gate in the curriculum unit. A passing verdict completes the unit.

This story exercises the most important structural claim of the curriculum-unit universe: a learner cannot reach this story without Lesson 1 mastery on record. The prerequisite chain is not a recommendation — it is enforced. The typed precondition `{ source: scene.foundations-mastery-check, outcome: mastery-demonstrated }` is the NSM encoding of this curriculum design decision.

## How We Know It Worked

- Lesson 2 is not reachable without a mastery-demonstrated verdict from Lesson 1
- The lesson explicitly connects Lesson 2 content to Lesson 1 vocabulary and examples
- The mastery check renders a verdict against the declared pass threshold
- A passing verdict completes the curriculum unit and records a unit-complete outcome

## Where It Can Go Wrong

**The Lesson 1 foundation is present in record but not in memory.** The learner passed Lesson 1 weeks ago and the understanding has decayed. Lesson 2 assumes active recall that is not there. The prerequisite gate checked the timestamp, not the durability of the knowledge.

**The Lesson 2 mastery check tests different knowledge than the lesson introduced.** The learner engaged with the interpretation concept but the assessment questions require skills the lesson did not exercise. The pass threshold is satisfied by a learner who misread the questions, not by one who understood the concept.

## Connections

- Follows from: `story.data-foundations-lesson`
