```json
{
  "id": "rule.perf-threshold",
  "type": "rule",
  "version": "1.0",
  "status": "deprecated",
  "owned_by": "test-harness",
  "category": "performance",
  "assertion": "response time < 500ms",
  "escalation_threshold": 2000,
  "applies_to": ["object.test-object"],
  "review_frequency": "every-release",
  "tags": ["test-corpus"]
}
```

# Rule: Performance Threshold (Retired, Test Fixture)

Deprecated (retired) rule that still declares `escalation_threshold`. A
retired rule must not trigger the SPIDR R dimension when referenced by a
scene's `rules_in_effect` (BUG-C14) — the P-dimension check must resolve the
rule through `participates()`, the same way sibling Pass 3 checks treat a
retired reference as unable to satisfy anything live.
