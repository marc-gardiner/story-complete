```json
{
  "id": "condition.test-condition",
  "type": "condition",
  "version": "1.0",
  "status": "active",
  "owned_by": "test-harness",
  "assertion": "The test condition is satisfied.",
  "satisfied_by": [],
  "tags": ["test-corpus"]
}
```
# Condition: Test Condition

This condition declares `satisfied_by: []` — an empty list. No scene can ever make this world state true. The condition is permanently unreachable and any typed precondition sourcing from it is unsatisfiable. Pass 3 must block per BR-I13.

Test fixture.
