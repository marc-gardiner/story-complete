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
    { "source": "scene.producing-scene", "outcome": "state-y" }
  ],
  "connections": {
    "follows_from": ["scene.producing-scene"],
    "leads_to": []
  }
}
```

# Scene: Consuming Scene

References { source: "scene.producing-scene", outcome: "state-y" } in a typed precondition. The source scene declares world_change containing only "state-x" — not "state-y". Pass 3 must block on typed_precondition_outcome_resolvable: the named outcome does not appear in the source's declared world_change array.

## Setup

Minimal fixture scene. Precondition references outcome "state-y" which is not declared by the source.

## The Interaction

Cannot execute — precondition is unresolvable.

## Expected Outcomes

- This scene should never be reached. `severity: blocking`

## When It Goes Wrong

The typed precondition references an outcome the source does not produce — validator blocks.

## World Change

N/A — unresolvable.

## Connections

- Follows from: scene.producing-scene
