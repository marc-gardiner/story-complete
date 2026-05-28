```json
{
  "id": "scene.consumer-scene",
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
  "milestone": "v1.0",
  "preconditions": [
    {
      "source": "scene.source-scene",
      "outcome": "output-a"
    }
  ],
  "connections": {
    "follows_from": [
      "scene.source-scene"
    ]
  },
  "scene_type": [
    "threshold",
    "resolution",
    "adversarial"
  ]
}
```

Test fixture — not evaluated for prose quality.

This scene is in milestone v1.0 but its typed precondition sources from
scene.source-scene which is in milestone v1.1. Since v1.1 > v1.0, the
precondition cannot be satisfied when v1.0 ships. Pass 3 must warn on
milestone.forward-coherence.

## Setup
Test fixture — minimal content.

## The Interaction
Test fixture — minimal content.

## Expected Outcomes
- outcome: precondition is satisfied. `severity: blocking`

## When It Goes Wrong
The source scene is in a later milestone — precondition is unsatisfiable at v1.0.

## World Change
Nothing produced by this scene in the fixture.

## Connections
- Follows from: scene.source-scene
