```json
{
  "id": "rule.reproduction-required",
  "type": "rule",
  "version": "1.0",
  "status": "stub",
  "category": "reliability",
  "assertion": "An issue may only be closed as 'resolved' if reproduction was confirmed; issues that cannot be reproduced must be closed as 'cannot-reproduce', never as 'resolved'.",
  "applies_to": ["object.reproduction-environment", "object.resolution-tracker"],
  "review_frequency": "every-sprint",
  "owned_by": "issue-triage"
}
```

Closing an issue as resolved without reproduction masks defects that may resurface — the closure outcome must honestly reflect whether the failure was ever confirmed.
