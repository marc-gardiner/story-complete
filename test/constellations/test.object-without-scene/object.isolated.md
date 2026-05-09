```json
{
  "id": "object.isolated",
  "type": "object",
  "version": "1.0",
  "status": "active",
  "owned_by": "test-harness",
  "tags": ["test-corpus"]
}
```

# Object: Isolated (Test Fixture)

This object exists with no scenes in the fixture that reference it as their `object` field. Pass 3 must warn that the object has no eval coverage — it is declared but never exercised.

## What This Does
Test fixture — not evaluated for prose quality.

## What It Does Not Do
Test fixture.

## What It Depends On
Test fixture.

## Connections
No scenes reference this object — intentional for this fixture.
