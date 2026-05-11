```json
{
  "id": "scene.consuming-scene",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "test",
  "primary_character": "character.test-character",
  "location": "location.test-location",
  "object": "object.test-object",
  "preconditions": [
    { "source": "scene.producing-scene", "outcome": "state-x" }
  ],
  "connections": {
    "follows_from": ["scene.producing-scene"],
    "leads_to": []
  }
}
```

# Scene: Consuming Scene

References { source: "scene.producing-scene", outcome: "state-x" } in a typed precondition. The source scene declares world_change with id "state-x". Pass 3 should resolve this successfully — no failure, no warning on the precondition itself.

## Setup

Minimal fixture scene. Precondition: state-x must be produced by scene.producing-scene.

## The Interaction

Scene executes after state-x is in the world.

## Expected Outcomes

- The typed precondition resolves. `severity: blocking`

## When It Goes Wrong

N/A — minimal fixture.

## World Change

No further world change.

## Connections

- Follows from: scene.producing-scene
