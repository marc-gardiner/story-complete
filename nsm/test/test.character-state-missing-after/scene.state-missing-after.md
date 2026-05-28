```json
{
  "id": "scene.state-missing-after",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "test-harness",
  "primary_character": "character.test-char",
  "location": "location.test-loc",
  "object": "object.test-obj",
  "scene_type": ["threshold", "happy-path", "adversarial", "resolution"],
  "character_state": {
    "emotional": "interested",
    "cognitive": "planning"
  },
  "connections": {
    "follows_from": [],
    "leads_to": []
  }
}
```
# Scene: State Missing After (Test Fixture)

This scene declares `character_state` (emotional: focused, cognitive: planning) but omits `character_state_after`. The emotional arc entry is specified but the exit state is not — Pass 3 must warn that BR-I14 is violated.

## Setup
Test fixture — not evaluated for prose quality.

## The Interaction
Test fixture.

## Expected Outcomes
- Character completes the interaction. `severity: blocking`

## When It Goes Wrong
Test fixture.

## World Change
No world change.

## Connections
Test fixture.
