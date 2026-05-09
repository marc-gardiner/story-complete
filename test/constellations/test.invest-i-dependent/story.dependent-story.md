```json
{
  "id": "story.dependent-story",
  "type": "story",
  "version": "1.0",
  "status": "active",
  "owned_by": "test",
  "character": "character.test-character",
  "story_type": "core-journey",
  "scenes": ["scene.happy-path-scene", "scene.adversarial-scene"],
  "world_effects": ["character has completed the journey"],
  "connections": {
    "follows_from": ["story.prior-story"],
    "leads_to": [],
    "foreshadows": []
  }
}
```

# Story: Dependent Story

Story with a non-empty follows_from[] connection and a valid adversarial scene. The only INVEST warning that should fire is invest.i-dependent-story — T is satisfied by the adversarial scene, V by the happy-path scene, E by world_effects and non-empty scenes[], S by scene count < 7.

## The Journey

Test fixture — not evaluated for prose quality.

## How We Know It Worked

Test fixture — not evaluated for prose quality.

## Where It Can Go Wrong

Test fixture — not evaluated for prose quality.

## Connections

Follows from story.prior-story — this is the condition under test (invest.i-dependent-story).
