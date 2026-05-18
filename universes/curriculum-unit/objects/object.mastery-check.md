```json
{
  "id": "object.mastery-check",
  "type": "object",
  "version": "1.0",
  "status": "active",
  "owned_by": "curriculum-unit",
  "outcomes": {
    "mastery-demonstrated": "the learner scored at or above the pass threshold and is cleared to advance",
    "mastery-failed": "the learner scored below the pass threshold and cannot advance until remediation is complete"
  },
  "exposes": ["mastery-demonstrated", "mastery-failed"],
  "tags": ["curriculum-unit"],
  "connections": {
    "scenes": [
      "scene.foundations-mastery-check",
      "scene.foundations-mastery-failure",
      "scene.interpretation-mastery-check",
      "scene.remediation-reassessment"
    ],
    "rules": ["rule.prerequisite-gate", "rule.remediation-required"]
  }
}
```

# Object: Mastery Check

## What This Does

Administers a gated assessment that determines whether a learner has understood the lesson concept well enough to advance. The mastery check produces one of two outcomes — mastery-demonstrated or mastery-failed — and those outcomes directly govern the prerequisite gate. There is no partial credit at the gate level: the learner either clears the threshold or they don't.

The questions are scenario-based, not recall-based. The learner is asked to apply the concept to a situation they have not seen before, not to reproduce the lesson's exact wording. This distinction matters: a learner who memorised the lesson can pass a recall check without understanding. Only scenario-based questions test whether the concept is portable.

## What It Does Not Do

The mastery check does not teach. It does not offer explanatory feedback during the check — only a post-submission summary. It does not allow re-attempts immediately after a failure. These constraints are governed by `rule.remediation-required` — the check enforces the gate, the rule enforces the re-engagement requirement.

## What It Depends On

The practice exercise (via the learner's precondition path) and the concept lesson before it. The mastery check assumes the learner has had adequate preparation — the design invariant is that a learner who engaged genuinely with the lesson and practice should be able to clear the threshold.

## Connections

- Scenes: `scene.foundations-mastery-check`, `scene.foundations-mastery-failure`, `scene.interpretation-mastery-check`, `scene.remediation-reassessment`
- Rules: `rule.prerequisite-gate`, `rule.remediation-required`
