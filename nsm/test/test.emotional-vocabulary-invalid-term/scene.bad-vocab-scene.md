```json
{
  "id": "scene.bad-vocab-scene",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "test-harness",
  "primary_character": "character.test-char",
  "location": "location.test-loc",
  "object": "object.test-obj",
  "scene_type": ["threshold", "happy-path", "adversarial", "resolution"],
  "character_state": {
    "emotional": "ecstatic"
  },
  "character_state_after": {
    "emotional": "ecstatic"
  },
  "connections": {
    "follows_from": [],
    "leads_to": []
  }
}
```
# Scene: Bad Vocab Scene (Test Fixture)

This scene declares `character_state.emotional: "ecstatic"` and `character_state_after.emotional: "ecstatic"`. The term "ecstatic" is not registered in the canonical emotion vocabulary (meta.emotion-vocabulary.yaml). Pass 3 must warn that the term is unrecognised and arc tracking may be inconsistent.

## Setup
Test fixture — not evaluated for prose quality.

## The Interaction
Test fixture.

## Expected Outcomes
- Character completes the interaction in an ecstatic state. `severity: blocking`

## When It Goes Wrong
Test fixture.

## World Change
No world change.

## Connections
Test fixture.
