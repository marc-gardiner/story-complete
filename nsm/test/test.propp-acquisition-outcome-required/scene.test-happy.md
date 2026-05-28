```json
{
  "id": "scene.test-happy",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "test-harness",
  "tags": [
    "test-corpus"
  ],
  "primary_character": "character.test-character",
  "location": "location.test-location",
  "object": "object.test-object",
  "scene_type": [
    "happy-path",
    "threshold",
    "resolution",
    "adversarial"
  ],
  "world_change": [
    {
      "id": "result-found",
      "outcome_type": "state-change",
      "description": "The system transitions to a new state"
    }
  ]
}
```

# Scene: Test Happy

Happy-path scene in a core-journey story. Declares a world_change outcome with
outcome_type: state-change — not a signal outcome. Combined with scene.test-adversarial
(also no signal), the story has no signal outcomes, triggering
propp.acquisition-outcome-required on story.test-story.

Test fixture — not evaluated for prose quality.

## Setup

Test fixture — not evaluated for prose quality.

## The Interaction

Test fixture — not evaluated for prose quality.

## Expected Outcomes

- State changes. `severity: blocking`

## When It Goes Wrong

N/A — minimal fixture.

## World Change

- `result-found` (state-change): system state updated.
