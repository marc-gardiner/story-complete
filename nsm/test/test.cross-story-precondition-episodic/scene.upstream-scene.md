```json
{
  "id": "scene.upstream-scene",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "test-harness",
  "primary_character": "character.support-char",
  "location": "location.support-loc",
  "object": "object.support-obj",
  "tags": ["test-corpus"],
  "connections": {"follows_from": [], "leads_to": [], "contrasts_with": [], "rules_in_effect": []},
  "scene_type": ["threshold", "resolution", "adversarial"],
  "world_change": [
    {"id": "state-x", "description": "The upstream story produces state-x, consumed across the story boundary"}
  ]
}
```

# Scene: Upstream Scene (Test Fixture)

Belongs to `story.upstream-story`. Produces `state-x`, which a scene in a *different*
story consumes as a typed precondition.

## Setup
Test fixture — not evaluated for prose quality.

## The Interaction
Test fixture.

## Expected Outcomes
- Test fixture outcome.

## When It Goes Wrong
Test fixture.
