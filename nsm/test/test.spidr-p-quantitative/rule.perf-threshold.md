```json
{
  "id": "rule.perf-threshold",
  "type": "rule",
  "version": "1.0",
  "status": "active",
  "owned_by": "test-harness",
  "category": "performance",
  "assertion": "response time < 500ms",
  "escalation_threshold": 2000,
  "applies_to": ["object.test-object"],
  "review_frequency": "every-release",
  "tags": ["test-corpus"]
}
```

# Rule: Performance Threshold (Test Fixture)

Rule that declares escalation_threshold — triggers SPIDR P dimension when
referenced by a scene's rules_in_effect.
