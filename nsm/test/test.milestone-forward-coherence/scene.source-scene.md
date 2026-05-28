```json
{
  "id": "scene.source-scene",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "test-harness",
  "tags": [
    "test-corpus"
  ],
  "primary_character": "character.test-char",
  "location": "location.test-loc",
  "object": "object.test-obj",
  "milestone": "v1.1",
  "world_change": [
    {
      "id": "output-a",
      "description": "source scene produced this outcome"
    }
  ],
  "scene_type": [
    "threshold",
    "resolution",
    "adversarial"
  ]
}
```

Test fixture — not evaluated for prose quality.

This scene is in milestone v1.1 and produces outcome `output-a`.

## Setup
Test fixture — minimal content.

## The Interaction
Test fixture — minimal content.

## Expected Outcomes
- outcome: output-a is produced. `severity: blocking`

## When It Goes Wrong
Milestone v1.1 is deferred.

## World Change
- output-a: source scene produced this outcome

## Connections
