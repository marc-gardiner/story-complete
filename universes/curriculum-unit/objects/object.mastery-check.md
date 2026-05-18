```json
{
  "id": "object.mastery-check",
  "type": "object",
  "version": "1.0",
  "status": "stub",
  "owned_by": "curriculum-unit",
  "outcomes": {
    "mastery-demonstrated": "the learner scored above the pass threshold and is cleared to advance",
    "mastery-failed": "the learner scored below the pass threshold and cannot advance until remediation is complete"
  },
  "exposes": ["mastery-demonstrated", "mastery-failed"],
  "tags": ["curriculum-unit"]
}
```

The gated assessment that determines whether a learner has understood the lesson well enough to advance.
