```json
{
  "id": "scene.data-heavy-scene",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "test",
  "primary_character": "character.test-character",
  "location": "location.test-location",
  "object": "object.test-object",
  "scene_type": "happy-path",
  "preconditions": [
    { "condition": "state-a is true" },
    { "condition": "state-b is true" },
    { "condition": "state-c is true" },
    { "condition": "state-d is true" }
  ],
  "connections": {
    "follows_from": [],
    "leads_to": [],
    "rules_in_effect": ["rule.test-rule-a"]
  }
}
```

# Scene: Data Heavy Scene

Scene with 4 preconditions — exactly 1 more than the spidr.d-many-preconditions threshold of 3. The D dimension is triggered. The story has only one triggered dimension, so spidr.story-1-dimension fires (inform only — no block).

## Setup

Test fixture — not evaluated for prose quality.

## The Interaction

Test fixture — not evaluated for prose quality.

## Expected Outcomes

- The scene completes with all preconditions satisfied. `severity: blocking`

## When It Goes Wrong

N/A — minimal fixture.

## World Change

No world change.

## Connections

Terminal scene.
