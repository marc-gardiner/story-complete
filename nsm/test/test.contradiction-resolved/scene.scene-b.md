```json
{
  "id": "scene.scene-b",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "test-harness",
  "primary_character": "character.support-char",
  "location": "location.support-loc",
  "object": "object.support-obj",
  "tags": ["test-corpus"],
  "resolution_note": "design decision documented: scene-b wins",
  "connections": {
    "follows_from": [],
    "leads_to": [],
    "contrasts_with": [],
    "rules_in_effect": []
  }
}
```

# Scene: Scene B (Test Fixture)

This scene is the target of the `contradicts` connection declared by `scene.scene-a`. The contradiction is unresolved. Pass 3 blocks on `scene.scene-a`; this scene is the context for understanding why.

## Setup
Test fixture — not evaluated for prose quality.

## The Interaction
Test fixture.

## Expected Outcomes
- The character achieves outcome Y (contradicts outcome X declared in scene.scene-a).

## When It Goes Wrong
Test fixture.

## World Change
Test fixture.

## Connections
Contradicted by: `scene.scene-a`.
