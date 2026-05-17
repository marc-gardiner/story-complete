```json
{
  "id": "rule.test-rule-a",
  "type": "rule",
  "version": "1.0",
  "status": "active",
  "owned_by": "test-harness",
  "tags": ["test-corpus"],
  "category": "privacy",
  "assertion": "all user data must be encrypted at rest",
  "applies_to": ["object.test-object"],
  "review_frequency": "every-release",
  "actant_roles": {
    "story.story-a": "Helper"
  }
}
```
# Rule: Test Rule A

Rule that declares `actant_roles` for `story.story-a` only. When a scene in `story.story-b`
references this rule via `rules_in_effect`, `story.story-b` is absent from `actant_roles` —
triggering `greimas.undeclared-actant-role`.

Test fixture — not evaluated for prose quality.
