```json
{
  "id": "scene.test-scene",
  "type": "scene",
  "owned_by": "test-harness",
  "version": "1.0",
  "status": "active",
  "primary_character": "character.test-char",
  "location": "location.test-loc",
  "object": "object.test-obj",
  "scene_type": [
    "happy-path",
    "adversarial"
  ],
  "pass_threshold": 0.8,
  "preconditions": [],
  "expected_outcomes": [
    {
      "id": "scene.test-scene/o1",
      "outcome": "User sees their result",
      "severity": "blocking",
      "telemetry": {
        "event": "event.not.in.registry"
      }
    }
  ],
  "world_change": [
    {
      "id": "result-seen",
      "description": "Test outcome recorded",
      "outcome_type": "state-change"
    }
  ],
  "connections": {
    "follows_from": [],
    "rules_in_effect": []
  }
}
```

# Scene: Test Scene

Test fixture — not evaluated for prose quality.

## Setup

Test fixture.

## The Interaction

Test fixture.

## Expected Outcomes

- **Primary outcome** — user sees their result. `severity: blocking`

## When It Goes Wrong

Test fixture.

## World Change

Test outcome recorded.

## Connections

Self-contained.
