```json
{
  "id": "scene.scene-b",
  "type": "scene",
  "version": "1.0",
  "status": "deprecated",
  "owned_by": "test-harness",
  "primary_character": "character.support-char",
  "location": "location.support-loc",
  "object": "object.support-obj",
  "tags": [
    "test-corpus"
  ],
  "preconditions": [
    {
      "source": "scene.scene-a",
      "outcome": "state-x"
    }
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
  ]
}
```

# Scene: Scene B (Test Fixture)

This scene declares a precondition requiring outcome `state-x` from `scene.scene-a`. However, `scene.scene-a` is not in `story.test-story.scenes[]` — it is not part of the story chain that leads to this scene.

Pass 2 passes because `scene.scene-a` exists as a node file (the reference resolves). Pass 3 blocks because `scene.scene-a` is not reachable via the story chain prior to this scene — the precondition is orphaned.

## Setup
Test fixture — not evaluated for prose quality.

## The Interaction
Test fixture.

## Expected Outcomes
- Test fixture outcome.

## When It Goes Wrong
Test fixture.

## World Change
Test fixture.

## Connections
Precondition source: `scene.scene-a` (not in story chain — intentional for this fixture).
