```json
{
  "id": "scene.signal-scene",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "test-harness",
  "tags": ["test-corpus"],
  "primary_character": "character.test-character",
  "location": "location.test-location",
  "object": "object.test-object",
  "scene_type": "happy-path",
  "world_change": [
    {
      "id": "match-found",
      "outcome_type": "signal",
      "description": "A match signal is emitted to the user"
    }
  ]
}
```
# Scene: Signal Scene

Scene that emits a `signal` outcome but has no paired `explanation` outcome
anywhere in the story — triggering `cov.signal-reaction-symmetry` warn on the story.

## Setup

Test fixture — not evaluated for prose quality.

## The Interaction

Test fixture — not evaluated for prose quality.

## Expected Outcomes

- Match signal is emitted. `severity: blocking`

## When It Goes Wrong

N/A — minimal fixture.

## World Change

- `match-found` (signal): emitted when the scene completes.
