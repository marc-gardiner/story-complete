```json
{
  "id": "object.practice-exercise",
  "type": "object",
  "version": "1.0",
  "status": "active",
  "owned_by": "curriculum-unit",
  "outcomes": {
    "exercise-completed": "the learner worked through the exercise and received feedback on their approach",
    "exercise-abandoned": "the learner did not complete the exercise — timed out or explicitly quit"
  },
  "exposes": ["exercise-completed", "exercise-abandoned"],
  "tags": ["curriculum-unit"],
  "connections": {
    "scenes": ["scene.foundations-practice"],
    "rules": ["rule.prerequisite-gate"]
  }
}
```

# Object: Practice Exercise

## What This Does

Presents a hands-on activity that asks the learner to apply the concept before the formal assessment. The practice exercise surfaces gaps while feedback is still low-stakes: a wrong answer in the practice reveals a misunderstanding before it becomes a failed mastery check. It bridges the concept lesson (introduction) and the mastery check (evaluation) by asking the learner to do something with what they learned.

The feedback on each practice question is explanatory, not just correctional — it does not say "wrong, the answer is X." It says "this is why X is correct in this situation," giving the learner a revised way to hold the concept before they sit the formal check.

## What It Does Not Do

The practice exercise does not issue a mastery verdict. Its outcome (exercise-completed or exercise-abandoned) is a precondition for the mastery check — not a substitute. A learner who completes the practice and understands nothing has still produced exercise-completed; the mastery check is the quality gate, not the practice.

## What It Depends On

The concept lesson. The practice exercise assumes the learner has encountered the concept framing and vocabulary. A learner who arrives at the practice without the concept introduction will not have the scaffolding to interpret the feedback.

## Connections

- Scenes: `scene.foundations-practice`
- Rules: `rule.prerequisite-gate`
