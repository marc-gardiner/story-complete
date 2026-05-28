```json
{
  "id": "scene.resolved",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "test",
  "primary_character": "character.test-character",
  "location": "location.test-location",
  "object": "object.test-object",
  "scene_type": [
    "resolution",
    "happy-path",
    "threshold",
    "adversarial"
  ],
  "pass_threshold": 0.8,
  "preconditions": [
    {
      "source": "scene.fork-scene",
      "outcome": "fork-attempted"
    }
  ],
  "world_change": [
    {
      "id": "issue-resolved",
      "description": "the issue was resolved successfully",
      "outcome_type": "state-change"
    }
  ],
  "connections": {
    "follows_from": [
      "scene.fork-scene"
    ]
  }
}
```

# Scene: Resolved

Terminal happy-path scene. Precondition satisfied by scene.fork-scene.

## Setup

Test fixture — not evaluated for prose quality.

## The Interaction

Test fixture — not evaluated for prose quality.

## Expected Outcomes

- The issue is resolved. `severity: blocking`
