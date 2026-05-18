```json
{
  "id": "rule.severity-classification",
  "type": "rule",
  "version": "1.0",
  "status": "stub",
  "category": "reliability",
  "assertion": "Every issue must have a severity label (critical, high, medium, or low) assigned before investigation work begins.",
  "applies_to": ["object.issue-classifier"],
  "review_frequency": "every-sprint",
  "owned_by": "issue-triage"
}
```

No issue may progress to investigation without a severity label — unlabelled issues cannot be correctly prioritised against other work in flight.
