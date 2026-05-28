```json
{
  "id": "scene.source-scene",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "test-harness",
  "primary_character": "character.test-char",
  "location": "location.test-loc",
  "object": "object.test-obj",
  "scene_type": ["standard"],
  "connections": {
    "follows_from": [],
    "leads_to": []
  }
}
```
# Scene: Source Scene (Test Fixture)

This scene is used as a typed precondition source by `scene.consumer-scene`. It declares no `world_change` key and no `outcomes` dict — it cannot produce any outcome. Pass 3 must warn that the source is incapable of satisfying the precondition it is expected to fulfil (BR-I9).

## Setup
Test fixture — not evaluated for prose quality.

## The Interaction
Test fixture.

## Expected Outcomes
- Test fixture. `severity: blocking`

## When It Goes Wrong
Test fixture.

## World Change
No world change — intentional for this fixture.

## Connections
Test fixture.
