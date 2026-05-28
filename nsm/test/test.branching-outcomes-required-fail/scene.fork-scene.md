```json
{
  "id": "scene.fork-scene",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "test",
  "primary_character": "character.test-character",
  "location": "location.test-location",
  "object": "object.test-object",
  "scene_type": [
    "standard",
    "adversarial",
    "threshold",
    "resolution"
  ],
  "pass_threshold": 0.8,
  "world_change": [
    {
      "id": "fork-attempted",
      "description": "the diagnostic step was attempted",
      "outcome_type": "state-change"
    }
  ],
  "connections": {
    "leads_to": [
      "scene.resolved",
      "scene.unresolved"
    ]
  }
}
```

# Scene: Fork Scene

Decision fork with only one world_change outcome — should trigger branching.outcomes-required
block in maintenance-service genre.

## Setup

Test fixture — not evaluated for prose quality.

## The Interaction

Test fixture — not evaluated for prose quality.

## Expected Outcomes

- The diagnostic step was attempted. `severity: blocking`

## When It Goes Wrong

This scene leads to two paths but declares only one outcome — the second path is unspecified.
