```json
{
  "id": "scene.happy-scene",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "test-harness",
  "primary_character": "character.test-char",
  "location": "location.test-loc",
  "object": "object.test-obj",
  "scene_type": ["threshold", "happy-path", "resolution"],
  "connections": {
    "follows_from": [],
    "leads_to": []
  }
}
```
# Scene: Happy Scene (Test Fixture)

This scene exercises `object.test-obj` as a happy-path scene only. No adversarial scene exercises `object.test-obj`, so BR-I6 warns on that object.

## Setup
Test fixture — not evaluated for prose quality.

## The Interaction
Test fixture.

## Expected Outcomes
- Character successfully interacts with the object. `severity: blocking`

## When It Goes Wrong
Test fixture.

## World Change
No world change.

## Connections
Test fixture.
