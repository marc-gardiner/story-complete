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
  "object": "object.test-object",
  "scene_type": "happy-path",
  "connections": {
    "rules_in_effect": ["rule.test-rule-a"]
  }
}
```
# Scene: Test Scene

Scene in `story.story-b` that references `rule.test-rule-a` via `rules_in_effect`.
The rule declares `actant_roles` only for `story.story-a`, so `story.story-b` is
absent — triggering the `greimas.undeclared-actant-role` warning on the rule.

## Setup

Test fixture — not evaluated for prose quality.

## The Interaction

Test fixture — not evaluated for prose quality.

## Expected Outcomes

- Scene completes. `severity: blocking`

## When It Goes Wrong

N/A — minimal fixture.

## World Change

No world change.
