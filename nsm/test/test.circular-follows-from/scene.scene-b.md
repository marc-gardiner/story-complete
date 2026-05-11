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
  "connections": {
    "follows_from": ["scene.scene-a"],
    "leads_to": [],
    "contrasts_with": [],
    "rules_in_effect": []
  }
}
```

# Scene: Scene B (Test Fixture)

This scene declares `follows_from: [scene.scene-a]`. Combined with scene.scene-a's `follows_from: [scene.scene-b]`, this creates a cycle. Pass 3 must detect and block on the circular chain.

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
Follows from: `scene.scene-a` (circular — intentional for this fixture).
