```json
{
  "id": "scene.gate-id-scene",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "test-harness",
  "primary_character": "character.test-char",
  "location": "location.test-loc",
  "object": "object.test-obj",
  "scene_type": "standard",
  "character_gate": "character.test-char",
  "tags": ["test-corpus"],
  "connections": {
    "follows_from": [],
    "leads_to": []
  }
}
```

# Scene: Gate ID Scene (Test Fixture)

The `character_gate` field contains a bare character node ID (`character.test-char`) instead
of an attribute expression like `character.experience_level == "senior"`. Pass 1 must warn.

## Setup
Test fixture — not evaluated for prose quality.

## The Interaction
Test fixture.

## Expected Outcomes
- Test fixture. `severity: blocking`

## When It Goes Wrong
Test fixture.

## World Change
No world change.

## Connections
Test fixture.
