```json
{
  "id": "story.untestable-story",
  "type": "story",
  "version": "1.0",
  "status": "active",
  "owned_by": "test",
  "character": "character.test-character",
  "story_type": "core-journey",
  "scenes": ["scene.happy-path-only"],
  "world_effects": ["character has completed the happy path"],
  "connections": {
    "follows_from": [],
    "leads_to": [],
    "foreshadows": []
  }
}
```

# Story: Untestable Story

Story with only a happy-path scene. No adversarial scene, no contrasts_with reference to one. invest.t-no-adversarial warns. All other INVEST checks pass: V (happy-path exists), I (no follows_from), E (scenes non-empty, world_effects declared), S (1 scene). Only T fires.

## The Journey

Test fixture — not evaluated for prose quality.

## How We Know It Worked

Test fixture — not evaluated for prose quality.

## Where It Can Go Wrong

Test fixture — not evaluated for prose quality.

## Connections

Self-contained.
