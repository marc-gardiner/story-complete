```json
{
  "id": "scene.test-scene",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "test-harness",
  "tags": ["test-corpus"],
  "primary_character": "character.test-character",
  "location": "location.test-location",
  "object": "object.source-object",
  "scene_type": "happy-path",
  "preconditions": [
    {
      "source": "object.source-object",
      "outcome": "hidden-outcome"
    }
  ]
}
```
# Scene: Test Scene

Scene with a typed precondition that references `hidden-outcome` from
`object.source-object`. That outcome exists in `object.source-object.outcomes`
(so Pass 3.3 passes), but it is absent from `object.source-object.exposes` —
the character cannot observe it from their narrative position.

Triggers `genette.focalization-violation` warn on this scene.

## Setup

Test fixture — not evaluated for prose quality.

## The Interaction

Test fixture — not evaluated for prose quality.

## Expected Outcomes

- Scene completes when precondition is satisfied. `severity: blocking`

## When It Goes Wrong

N/A — minimal fixture.

## World Change

No world change.
