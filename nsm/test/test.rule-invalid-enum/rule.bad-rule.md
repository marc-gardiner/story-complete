```json
{
  "id": "rule.bad-rule",
  "type": "rule",
  "version": "1.0",
  "status": "active",
  "owned_by": "test",
  "category": "database",
  "assertion": "Response time must be under 200ms",
  "applies_to": ["object.widget"],
  "review_frequency": "daily"
}
```

# Rule: Bad Rule (test fixture)

Rule node with two invalid enum values: category "database" is not in the allowed set,
and review_frequency "daily" is not in the allowed set. Pass 1 must block on both.
