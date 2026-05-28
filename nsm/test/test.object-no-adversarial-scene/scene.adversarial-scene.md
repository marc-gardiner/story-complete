```json
{
  "id": "scene.adversarial-scene",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "test-harness",
  "primary_character": "character.test-char",
  "location": "location.test-loc",
  "object": "object.support-obj",
  "scene_type": ["adversarial"],
  "connections": {
    "follows_from": [],
    "leads_to": []
  }
}
```
# Scene: Adversarial Scene (Test Fixture)

This scene exercises `object.support-obj` as an adversarial scene. `object.support-obj` therefore has adversarial coverage and does not trigger BR-I6. Only `object.test-obj` (exercised solely by the happy-path scene) triggers the warning.

## Setup
Test fixture — not evaluated for prose quality.

## The Interaction
Test fixture.

## Expected Outcomes
- The adversarial condition is surfaced. `severity: blocking`

## When It Goes Wrong
Test fixture.

## World Change
No world change.

## Connections
Test fixture.
