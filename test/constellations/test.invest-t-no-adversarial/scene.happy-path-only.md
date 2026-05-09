```json
{
  "id": "scene.happy-path-only",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "test",
  "primary_character": "character.test-character",
  "location": "location.test-location",
  "object": "object.test-object",
  "scene_type": "happy-path",
  "connections": {
    "follows_from": [],
    "leads_to": [],
    "contrasts_with": []
  }
}
```

# Scene: Happy Path Only

Only scene in the story. scene_type is happy-path only — no adversarial scene and no contrasts_with reference to an adversarial scene. invest.t-no-adversarial should warn.

## Setup

Test fixture — not evaluated for prose quality.

## The Interaction

Test fixture — not evaluated for prose quality.

## Expected Outcomes

- The scene completes successfully. `severity: blocking`

## When It Goes Wrong

N/A — this is a happy-path-only fixture. The absence of this section's content is the condition under test.

## World Change

No world change.

## Connections

Terminal — no leads_to, no contrasts_with to adversarial scene.
