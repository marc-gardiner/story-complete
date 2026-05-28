```json
{
  "id": "scene.test-scene",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "test-harness",
  "primary_character": "character.test-char",
  "location": "location.test-loc",
  "object": "object.test-obj",
  "scene_type": ["threshold", "happy-path", "adversarial"],
  "connections": {
    "follows_from": [],
    "leads_to": []
  }
}
```
# Scene: Test Scene (Test Fixture)

This scene has scene_type values: threshold, happy-path, adversarial. The "resolution" type is deliberately absent. The containing story therefore has no resolution scene, which triggers BR-I11 (Pass 3 block).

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
