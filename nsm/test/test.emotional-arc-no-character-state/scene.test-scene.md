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
  "scene_type": ["threshold", "happy-path", "adversarial", "resolution"],
  "connections": {
    "follows_from": [],
    "leads_to": []
  }
}
```
# Scene: Test Scene (Test Fixture)

This scene deliberately omits `character_state`. The containing story (`story.test-story`) declares an `emotional_arc`. Because this scene has no `character_state`, the emotional arc cannot be traced through it — Pass 3 must warn per BR-I15.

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
