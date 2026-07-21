```json
{
  "id": "scene.consumer-scene",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "test-harness",
  "primary_character": "character.support-char",
  "location": "location.support-loc",
  "object": "object.support-obj",
  "tags": ["test-corpus"],
  "preconditions": [{"source": "scene.upstream-scene", "outcome": "state-x"}],
  "connections": {"follows_from": [], "leads_to": [], "contrasts_with": [], "rules_in_effect": []},
  "scene_type": ["threshold", "resolution", "adversarial"]
}
```

# Scene: Consumer Scene (Test Fixture)

Belongs to `story.downstream-story`. Its typed precondition sources `state-x` from
`scene.upstream-scene`, which lives in another story. This story declares no `follows_from`, so nothing orders the two stories and the precondition is orphaned.

## Setup
Test fixture — not evaluated for prose quality.

## The Interaction
Test fixture.

## Expected Outcomes
- Test fixture outcome.

## When It Goes Wrong
Test fixture.
