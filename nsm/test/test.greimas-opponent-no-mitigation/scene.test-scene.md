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

Scene that exercises `rule.test-rule-a`. The rule plays Opponent in the parent story
but has no mitigation declared.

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
