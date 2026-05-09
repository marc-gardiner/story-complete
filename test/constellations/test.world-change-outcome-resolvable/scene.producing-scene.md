```json
{
  "id": "scene.producing-scene",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "test",
  "primary_character": "character.test-character",
  "location": "location.test-location",
  "object": "object.test-object",
  "world_change": [
    {
      "id": "state-x",
      "description": "the world has transitioned to state-x after this scene"
    }
  ],
  "connections": {
    "follows_from": [],
    "leads_to": ["scene.consuming-scene"]
  }
}
```

# Scene: Producing Scene

Declares world_change with outcome "state-x". The consuming scene references this outcome in a typed precondition. The validator should resolve it successfully.

## Setup

Minimal fixture scene.

## The Interaction

Scene executes and produces state-x.

## Expected Outcomes

- The scene produces outcome state-x. `severity: blocking`

## When It Goes Wrong

N/A — minimal fixture.

## World Change

state-x is now true.

## Connections

- Leads to: scene.consuming-scene
