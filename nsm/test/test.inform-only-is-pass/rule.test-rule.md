```json
{
  "id": "rule.test-rule",
  "type": "rule",
  "version": "1.0",
  "status": "active",
  "owned_by": "test",
  "category": "reliability",
  "assertion": "the interaction completes without data loss",
  "applies_to": ["object.test-object"],
  "review_frequency": "every-release"
}
```

# Rule: Test Rule

Minimal rule node for fixture use. Declares no `escalation_threshold` — a
quantitative rule would trigger the SPIDR P dimension.
