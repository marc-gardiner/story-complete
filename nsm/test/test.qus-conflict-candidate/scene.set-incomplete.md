```json
{
  "id": "scene.set-incomplete",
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
      "id": "profile-abandoned",
      "description": "character left profile incomplete",
      "sets": { "profile-status": "incomplete" }
    }
  ]
}
```

Test fixture — not evaluated for prose quality.

This scene sets world-state key `profile-status` to `incomplete`.
scene.set-complete sets the same key to `complete`.
No contradicts edge exists, so Pass 3 must warn on qus.conflict-free-candidate
(the warn is emitted on scene.set-complete, the lexically-first scene in the pair).

## Setup
Test fixture — minimal content.

## The Interaction
Test fixture — minimal content.

## Expected Outcomes
- outcome: profile-status is set to incomplete. `severity: blocking`

## When It Goes Wrong
scene.set-complete also runs and sets a conflicting value.

## World Change
- profile-abandoned: character left profile incomplete (sets profile-status=incomplete)

## Connections
