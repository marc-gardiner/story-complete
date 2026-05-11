```json
{
  "id": "story.no-happy-path-story",
  "type": "story",
  "version": "1.0",
  "status": "active",
  "owned_by": "test",
  "character": "character.test-character",
  "story_type": "core-journey",
  "scenes": ["scene.adversarial-only-scene"],
  "world_effects": ["character has encountered the failure mode"],
  "connections": {
    "follows_from": [],
    "leads_to": [],
    "foreshadows": []
  }
}
```

# Story: No Happy Path Story

Story with only an adversarial scene. No happy-path scene means the designed success case is unspecified — invest.v-no-happy-path warns. T is satisfied (adversarial exists), I is satisfied (no follows_from), E is satisfied (has scenes and world_effects), S is satisfied (1 scene). Only V fires.

## The Journey

Test fixture — not evaluated for prose quality.

## How We Know It Worked

Test fixture — not evaluated for prose quality.

## Where It Can Go Wrong

Test fixture — not evaluated for prose quality.

## Connections

Self-contained.
