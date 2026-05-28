```json
{
  "id": "scene.scene-b",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "test-harness",
  "primary_character": "character.test-char",
  "location": "location.other-loc",
  "object": "object.other-obj",
  "scene_type": [
    "standard",
    "happy-path",
    "threshold",
    "resolution",
    "adversarial"
  ],
  "connections": {
    "follows_from": [],
    "leads_to": []
  }
}
```
# Scene: Scene B (Test Fixture)

This scene is the contrast target for `scene.scene-a`. It shares only `primary_character` (character.test-char) with scene-a — location and object differ. With only 1 of 3 shared elements, the contrasts_with claim does not meet the integrity rule minimum of 2.

## Setup
Test fixture — not evaluated for prose quality.

## The Interaction
Test fixture.

## Expected Outcomes
- Character achieves outcome B. `severity: blocking`

## When It Goes Wrong
Test fixture.

## World Change
No world change.

## Connections
Test fixture.
