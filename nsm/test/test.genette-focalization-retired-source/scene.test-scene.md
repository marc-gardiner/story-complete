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

Scene with a typed precondition sourcing `hidden-outcome` from a *deprecated*
object.source-object. Must not trigger genette.focalization-violation
(BUG-C16).

## Setup

Test fixture — not evaluated for prose quality.

## The Interaction

Test fixture — not evaluated for prose quality.

## Expected Outcomes

- Scene completes when precondition is satisfied.

## When It Goes Wrong

N/A — minimal fixture.

## World Change

No world change.
