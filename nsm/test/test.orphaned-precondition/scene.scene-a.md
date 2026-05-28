```json
{
  "id": "scene.scene-a",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "test-harness",
  "primary_character": "character.support-char",
  "location": "location.support-loc",
  "object": "object.support-obj",
  "tags": [
    "test-corpus"
  ],
  "connections": {
    "follows_from": [],
    "leads_to": [],
    "contrasts_with": [],
    "rules_in_effect": []
  },
  "scene_type": [
    "threshold",
    "resolution",
    "adversarial"
  ],
  "world_change": [
    {
      "id": "state-x",
      "description": "Scene A produces state-x — the outcome referenced by scene.scene-b's typed precondition"
    }
  ]
}
```

# Scene: Scene A (Test Fixture)

This scene exists as a node file but is **not included in `story.test-story.scenes[]`**. This is the fixture condition: scene.scene-b declares a precondition sourced from this scene, but since this scene is not in the story chain, that precondition is orphaned.

Pass 2 passes — the node file exists, so the reference resolves. Pass 3 fails — the node is not reachable via the story chain prior to scene.scene-b.

## Setup
Test fixture — not evaluated for prose quality.

## The Interaction
Test fixture.

## Expected Outcomes
- Test fixture outcome.

## When It Goes Wrong
Test fixture.

## World Change
Produces outcome `state-x`.

## Connections
Test fixture.
