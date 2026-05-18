```json
{
  "id": "rule.remediation-required",
  "type": "rule",
  "version": "1.0",
  "status": "stub",
  "owned_by": "curriculum-unit",
  "category": "physics",
  "assertion": "A learner who fails a mastery check must complete at least one remediation cycle before re-attempting the same assessment.",
  "applies_to": ["object.mastery-check"],
  "review_frequency": "on-world-change",
  "tags": ["curriculum-unit"]
}
```

Immediate re-attempts after failure produce no learning — they produce guessing. This rule enforces a minimum re-engagement with the material before another attempt is permitted.
