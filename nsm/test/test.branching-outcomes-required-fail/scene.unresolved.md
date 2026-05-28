```json
{
  "id": "scene.unresolved",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "test",
  "primary_character": "character.test-character",
  "location": "location.test-location",
  "object": "object.test-object",
  "scene_type": [
    "resolution",
    "adversarial",
    "threshold"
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
      "id": "issue-unresolved",
      "description": "the issue could not be resolved and was closed as cannot-reproduce",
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

# Scene: Unresolved

Terminal adversarial scene. Precondition satisfied by scene.fork-scene.

## Setup

Test fixture — not evaluated for prose quality.

## The Interaction

Test fixture — not evaluated for prose quality.

## Expected Outcomes

- The issue could not be reproduced. `severity: blocking`
