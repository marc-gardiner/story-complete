```json
{
  "id": "scene.failure-path",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "test",
  "primary_character": "character.test-character",
  "location": "location.test-location",
  "object": "object.test-object",
  "scene_type": "standard",
  "coverage_role": "adversarial",
  "connections": {
    "follows_from": [],
    "leads_to": [],
    "contrasts_with": []
  }
}
```

# Scene: Failure Path

Structural scene_type only (standard); the failure-mode classification is carried by `coverage_role: adversarial` (schema v1.10). This scene satisfies INVEST T without any semantic value in scene_type.

## Setup

Test fixture — not evaluated for prose quality.

## The Interaction

Test fixture — not evaluated for prose quality.

## Expected Outcomes

- The failure is handled as specified. `severity: blocking`

## When It Goes Wrong

This scene is the failure-mode specification.

## World Change

No world change.

## Connections

Self-contained.
