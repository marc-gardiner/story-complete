```json
{
  "id": "story.fat-story",
  "type": "story",
  "version": "1.0",
  "status": "active",
  "owned_by": "test",
  "character": "character.test-character",
  "story_type": "core-journey",
  "scenes": [
    "scene.scene-1",
    "scene.scene-2",
    "scene.scene-3",
    "scene.scene-4",
    "scene.scene-5",
    "scene.scene-6",
    "scene.scene-7-happy",
    "scene.scene-8-adversarial"
  ],
  "world_effects": ["character has completed the journey"],
  "connections": {
    "follows_from": [],
    "leads_to": [],
    "foreshadows": []
  }
}
```

# Story: Fat Story

Story with 8 scenes — one more than the invest.s-oversized threshold of 7. Only invest.s-oversized should warn: V is satisfied (scenes 1-7 are happy-path), T is satisfied (scene 8 is adversarial), I is satisfied (no follows_from), E is satisfied (scenes non-empty, world_effects declared), S fires.

## The Journey

Test fixture — not evaluated for prose quality.

## How We Know It Worked

Test fixture — not evaluated for prose quality.

## Where It Can Go Wrong

Test fixture — not evaluated for prose quality.

## Connections

Self-contained.
