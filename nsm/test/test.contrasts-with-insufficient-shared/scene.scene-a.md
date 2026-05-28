```json
{
  "id": "scene.scene-a",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "test-harness",
  "primary_character": "character.test-char",
  "location": "location.test-loc",
  "object": "object.test-obj",
  "scene_type": ["threshold", "happy-path", "adversarial", "resolution"],
  "connections": {
    "follows_from": [],
    "leads_to": [],
    "contrasts_with": ["scene.scene-b"]
  }
}
```
# Scene: Scene A (Test Fixture)

This scene declares `contrasts_with: ["scene.scene-b"]`. Scene A has character: character.test-char, location: location.test-loc, object: object.test-obj. Scene B has character: character.test-char, location: location.other-loc, object: object.other-obj. Only the character is shared (1 of 3). The integrity rule requires at least 2 shared — Pass 3 must warn per BR-C3.

## Setup
Test fixture — not evaluated for prose quality.

## The Interaction
Test fixture.

## Expected Outcomes
- Character achieves outcome A. `severity: blocking`

## When It Goes Wrong
Test fixture.

## World Change
No world change.

## Connections
Contrasts with: `scene.scene-b` (only character shared — intentional for this fixture).
