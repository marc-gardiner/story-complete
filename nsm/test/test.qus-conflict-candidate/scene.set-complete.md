```json
{
  "id": "scene.set-complete",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "test-harness",
  "tags": ["test-corpus"],
  "primary_character": "character.test-char",
  "location": "location.test-loc",
  "object": "object.test-obj",
  "world_change": [
    {
      "id": "profile-finalised",
      "description": "character has completed profile",
      "sets": { "profile-status": "complete" }
    }
  ]
}
```

Test fixture — not evaluated for prose quality.

This scene sets world-state key `profile-status` to `complete`.
scene.set-incomplete sets the same key to `incomplete`.
No contradicts edge exists between them, so Pass 3 must warn on
qus.conflict-free-candidate.

## Setup
Test fixture — minimal content.

## The Interaction
Test fixture — minimal content.

## Expected Outcomes
- outcome: profile-status is set to complete. `severity: blocking`

## When It Goes Wrong
scene.set-incomplete also runs and sets a conflicting value.

## World Change
- profile-finalised: character has completed profile (sets profile-status=complete)

## Connections
