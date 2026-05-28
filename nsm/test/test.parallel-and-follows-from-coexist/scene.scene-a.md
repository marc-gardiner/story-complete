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
    "follows_from": ["scene.scene-b"],
    "leads_to": [],
    "runs_parallel_to": ["scene.scene-b"]
  }
}
```
# Scene: Scene A (Test Fixture)

This scene declares both `follows_from: ["scene.scene-b"]` and `runs_parallel_to: ["scene.scene-b"]`. These are semantically contradictory — a scene cannot both be causally dependent on (and therefore temporally subsequent to) and simultaneous with the same scene. Per the connection type integrity rule for `runs_parallel_to`, this coexistence is prohibited. Pass 3 must warn per BR-C4.

## Setup
Test fixture — not evaluated for prose quality.

## The Interaction
Test fixture.

## Expected Outcomes
- Character proceeds after scene B. `severity: blocking`

## When It Goes Wrong
Test fixture.

## World Change
No world change.

## Connections
Follows from and runs parallel to `scene.scene-b` — intentional for this fixture to trigger BR-C4.
