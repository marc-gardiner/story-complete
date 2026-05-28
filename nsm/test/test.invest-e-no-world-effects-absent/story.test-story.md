```json
{
  "id": "story.test-story",
  "type": "story",
  "version": "1.0",
  "status": "active",
  "owned_by": "test-harness",
  "character": "character.test-char",
  "story_type": "onboarding",
  "scenes": [
    "scene.test-scene"
  ],
  "connections": {
    "follows_from": [],
    "leads_to": [],
    "foreshadows": []
  }
}
```
# Story: Test Story (Test Fixture)

This story deliberately omits the `world_effects` key entirely (not present-but-empty — the existing check covers an empty list). The absent key means the definition of done is fully undeclared. Pass 3 must warn per BR-IV4 (INVEST E criterion).

## The Journey
Test fixture — not evaluated for prose quality.
## How We Know It Worked
Test fixture.
## Where It Can Go Wrong
Test fixture.
## Connections
Self-contained.
