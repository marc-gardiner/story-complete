```json
{
  "id": "rule.prerequisite-gate",
  "type": "rule",
  "version": "1.0",
  "status": "stub",
  "owned_by": "curriculum-unit",
  "category": "physics",
  "assertion": "A learner must demonstrate mastery of lesson N before the system unlocks lesson N+1.",
  "applies_to": ["object.mastery-check"],
  "review_frequency": "on-world-change",
  "tags": ["curriculum-unit"]
}
```

The prerequisite rule is the fundamental constraint of a serialized curriculum: knowledge is sequential. This rule makes the prerequisite chain enforceable — bypassing it means the learner arrives at a concept they have no foundation to understand.
