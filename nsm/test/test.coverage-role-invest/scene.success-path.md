```json
{
  "id": "scene.success-path",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "test",
  "primary_character": "character.test-character",
  "location": "location.test-location",
  "object": "object.test-object",
  "scene_type": "standard",
  "coverage_role": "happy-path",
  "connections": {
    "follows_from": [],
    "leads_to": [],
    "contrasts_with": []
  }
}
```

# Scene: Success Path

Structural scene_type only (standard); the success classification is carried by `coverage_role: happy-path` (schema v1.10). This scene satisfies INVEST V without any semantic value in scene_type.

## Setup

Test fixture — not evaluated for prose quality.

## The Interaction

Test fixture — not evaluated for prose quality.

## Expected Outcomes

- The scene completes successfully. `severity: blocking`

## When It Goes Wrong

Covered by scene.failure-path.

## World Change

No world change.

## Connections

Self-contained.
