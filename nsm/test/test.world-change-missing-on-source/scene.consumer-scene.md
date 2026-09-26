```json
{
  "id": "scene.consumer-scene",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "test-harness",
  "primary_character": "character.test-char",
  "location": "location.test-loc",
  "object": "object.test-obj",
  "scene_type": ["threshold", "happy-path", "adversarial", "resolution"],
  "preconditions": [
    { "source": "scene.source-scene", "outcome": "test-outcome" }
  ],
  "connections": {
    "follows_from": ["scene.source-scene"],
    "leads_to": []
  }
}
```
# Scene: Consumer Scene (Test Fixture)

This scene has a typed precondition requiring outcome `test-outcome` from `scene.source-scene`. Because `scene.source-scene` declares no `world_change`, the precondition cannot be satisfied. Pass 3 warns on the source (BR-I9) *and* blocks on the typed precondition mismatch (BR-I8) — the named outcome plainly does not exist against an empty world_change (BUG-C12: an empty world_change used to fall through to the object-shaped `outcomes{}` branch, which is always empty for a scene, so the block never fired).

## Setup
Test fixture — not evaluated for prose quality.

## The Interaction
Test fixture.

## Expected Outcomes
- Character proceeds after precondition is satisfied.

## When It Goes Wrong
Test fixture.

## World Change
No world change.

## Connections
Follows from `scene.source-scene`.
