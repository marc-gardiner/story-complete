```json
{
  "id": "object.concept-lesson",
  "type": "object",
  "version": "1.0",
  "status": "active",
  "owned_by": "curriculum-unit",
  "outcomes": {
    "concept-introduced": "the learner has engaged with the lesson content and can articulate the core idea",
    "concept-missed": "the learner disengaged or misunderstood the lesson and cannot articulate the core idea"
  },
  "exposes": ["concept-introduced", "concept-missed"],
  "tags": ["curriculum-unit"],
  "connections": {
    "scenes": [
      "scene.first-concept-introduction",
      "scene.interpretation-concept-introduction",
      "scene.remediation-cycle"
    ],
    "rules": ["rule.prerequisite-gate"]
  }
}
```

# Object: Concept Lesson

## What This Does

Delivers the instructional content for one lesson — the framing, examples, vocabulary, and worked demonstrations for a single concept. The concept lesson is the entry point of every story in this universe: it introduces the idea before the learner is asked to apply or be evaluated on it.

A concept lesson does not teach by telling. It teaches by showing: concrete examples from familiar domains, vocabulary introduced after the concept is understood rather than before, and a framing that makes the learner want to know what comes next. The two outcomes — concept-introduced and concept-missed — are not test results. They are observable states: the learner either comes away able to articulate the idea in their own words, or they don't.

## What It Does Not Do

A concept lesson does not evaluate mastery. It does not issue a pass or fail verdict. It does not gate progression. It introduces — the mastery check governs whether the introduction was sufficient. A concept lesson that tries to do both conflates the practice space and the evaluation space, destroying the low-stakes atmosphere that makes learning possible.

## What It Depends On

Nothing. The concept lesson is the first object encountered in any lesson. It has no upstream dependency. Its outputs (concept-introduced, concept-missed) feed the practice exercise and, transitively, the mastery check.

## Connections

- Scenes: `scene.first-concept-introduction`, `scene.interpretation-concept-introduction`, `scene.remediation-cycle`
- Rules: `rule.prerequisite-gate`
