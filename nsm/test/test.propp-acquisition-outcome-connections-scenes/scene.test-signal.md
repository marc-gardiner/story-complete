```json
{
  "id": "scene.test-signal",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "test-harness",
  "tags": ["test-corpus"],
  "primary_character": "character.test-character",
  "location": "location.test-location",
  "object": "object.test-object",
  "scene_type": ["happy-path", "threshold", "resolution"],
  "world_change": [
    {
      "id": "signal-found",
      "outcome_type": "signal",
      "description": "The primary value signal is delivered"
    }
  ]
}
```

# Scene: Test Signal

Happy-path scene declaring a world_change outcome with outcome_type: signal. Its
story references it only via `connections.scenes` (the top-level `scenes[]` is
empty) — B3c must still see this scene and not report a false positive
(BUG-C09).

Test fixture — not evaluated for prose quality.

## Setup

Test fixture — not evaluated for prose quality.

## The Interaction

Test fixture — not evaluated for prose quality.

## Expected Outcomes

- The signal outcome is delivered.

## When It Goes Wrong

N/A — minimal fixture.

## World Change

- `signal-found` (signal): primary value signal delivered.
