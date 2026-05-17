```json
{
  "id": "rule.test-rule-a",
  "type": "rule",
  "version": "1.0",
  "status": "active",
  "owned_by": "test-harness",
  "tags": ["test-corpus"],
  "category": "privacy",
  "assertion": "consent must be obtained before collecting personal data",
  "applies_to": ["object.test-object"],
  "review_frequency": "every-release",
  "actant_roles": {
    "story.test-story": "Opponent"
  }
}
```
# Rule: Test Rule A

Rule that plays `Opponent` in `story.test-story` via `actant_roles`, but declares
no `mitigation` field — triggering `greimas.opponent-without-mitigation`.

Test fixture — not evaluated for prose quality.
