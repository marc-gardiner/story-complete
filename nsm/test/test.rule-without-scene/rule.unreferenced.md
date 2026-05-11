```json
{
  "id": "rule.unreferenced",
  "type": "rule",
  "version": "1.0",
  "status": "active",
  "owned_by": "test-harness",
  "category": "reliability",
  "assertion": "Test fixture rule assertion — not evaluated for content quality.",
  "applies_to": ["object.support-obj"],
  "review_frequency": "every-release",
  "tags": ["test-corpus"]
}
```

# Rule: Unreferenced (Test Fixture)

This rule exists with no scenes in the fixture that include it in their `connections.rules_in_effect`. Pass 3 must warn that the rule has no scene exercising it — a rule that is never tested cannot be empirically validated.

## What This Rule Enforces
Test fixture — not evaluated for prose quality.

## Consequence of Violation
Test fixture.

## Connections
No scene lists this rule in rules_in_effect — intentional for this fixture.
