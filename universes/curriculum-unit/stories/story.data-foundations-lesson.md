```json
{
  "id": "story.data-foundations-lesson",
  "type": "story",
  "version": "1.0",
  "status": "active",
  "character": "character.novice-learner",
  "story_type": "onboarding",
  "owned_by": "curriculum-unit",
  "scenes": [
    "scene.first-concept-introduction",
    "scene.foundations-practice",
    "scene.foundations-mastery-check",
    "scene.foundations-mastery-failure"
  ],
  "world_effects": [
    "character has engaged with Lesson 1 content",
    "character holds a mastery verdict — either mastery-demonstrated (unlocks Lesson 2) or mastery-failed (opens remediation)"
  ],
  "emotional_arc": [
    {
      "scene": "scene.first-concept-introduction",
      "beat": "threshold crossed — anxiety gives way to curiosity when the material turns out to be concrete, not technical"
    },
    {
      "scene": "scene.foundations-practice",
      "beat": "effort committed — the learner invests in practice, discovering gaps they did not know existed; feedback reshapes the concept"
    },
    {
      "scene": "scene.foundations-mastery-check",
      "beat": "verdict received — the score confirms the understanding is real; relief sharpens into confidence"
    },
    {
      "scene": "scene.foundations-mastery-failure",
      "beat": "verdict received — the score confirms the fear; the gap is larger than the practice suggested; disappointment is the honest response"
    }
  ],
  "tags": ["curriculum-unit"],
  "connections": {
    "leads_to": ["story.data-interpretation-lesson", "story.lesson-remediation"]
  }
}
```

# Story: Data Foundations Lesson

## The Journey

A professional with no data background opens the curriculum for the first time. They expect the material to be either condescending or impenetrable. Lesson 1 — what data is — begins with a concrete, non-technical framing that lands. The learner works through a practice exercise, committing effort and receiving feedback that corrects without diminishing. The lesson ends at a fork: a mastery check with two possible verdicts. A passing score unlocks Lesson 2. A failing score triggers the remediation path and keeps Lesson 2 locked.

The adversarial resolution is not an accident — it is the lesson's most important event. A curriculum that models only the passing path has not modelled learning. The prerequisite gate is the structural claim this universe makes: sequencing is a design decision, not a workflow detail.

## How We Know It Worked

- The learner can articulate what data is in non-technical terms after the concept section
- The practice exercise surfaces gaps before the mastery check — not during it
- The mastery check renders an unambiguous verdict: pass or fail, with the threshold visible
- A passing verdict unlocks Lesson 2 without any further action from the learner
- A failing verdict opens the remediation path immediately — the learner is never left without a next step

## Where It Can Go Wrong

**The learner pattern-matches without understanding.** They pass the practice and the mastery check by elimination but hold no durable understanding of the concept. Lesson 2 will fail immediately when it assumes Lesson 1 knowledge they do not have.

**The mastery check threshold is set too low.** A learner with a fragile understanding passes and advances. The downstream lesson fails because the prerequisite was satisfied in form but not in substance.

## Connections

- Leads to: `story.data-interpretation-lesson` (if mastery-demonstrated)
- Leads to: `story.lesson-remediation` (if mastery-failed)
