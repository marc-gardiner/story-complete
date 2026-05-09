```json
{
  "id": "scene.adversarial-only-scene",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "test",
  "primary_character": "character.test-character",
  "location": "location.test-location",
  "object": "object.test-object",
  "scene_type": "adversarial",
  "connections": {
    "follows_from": [],
    "leads_to": []
  }
}
```

# Scene: Adversarial Only Scene

Story has only this scene — no happy-path scene. Satisfies T (adversarial exists) but fails V (no happy-path scene).

## Setup

Test fixture — not evaluated for prose quality.

## The Interaction

Test fixture — not evaluated for prose quality.

## Expected Outcomes

- The scene specifies a failure mode. `severity: blocking`

## When It Goes Wrong

N/A — minimal fixture.

## World Change

No world change.

## Connections

Terminal scene with no leads_to.
