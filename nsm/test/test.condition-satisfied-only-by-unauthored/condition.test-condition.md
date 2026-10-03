```json
{
  "id": "condition.test-condition",
  "type": "condition",
  "version": "1.0",
  "status": "active",
  "owned_by": "test-harness",
  "assertion": "The test condition is satisfied.",
  "satisfied_by": ["scene.unauthored"],
  "tags": ["test-corpus"]
}
```
# Condition: Test Condition

This condition names one scene in `satisfied_by`, but that scene is a stub — nobody has written it, so it produces no world state. The list is non-empty and the condition is exactly as unreachable as one declaring `satisfied_by: []`. Pass 3 must block per BR-I13 (BUG-A11).

Test fixture.
