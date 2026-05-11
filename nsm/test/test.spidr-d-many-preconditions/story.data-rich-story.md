```json
{
  "id": "story.data-rich-story",
  "type": "story",
  "version": "1.0",
  "status": "active",
  "owned_by": "test",
  "character": "character.test-character",
  "story_type": "core-journey",
  "scenes": ["scene.data-heavy-scene"],
  "world_effects": ["character has completed the data-heavy interaction"],
  "connections": {
    "follows_from": [],
    "leads_to": [],
    "foreshadows": []
  }
}
```

# Story: Data Rich Story

Story with a single scene that has 4 preconditions (> 3 threshold). spidr.d-many-preconditions triggers on the scene (D dimension inform). Story triggers exactly 1 SPIDR dimension, so spidr.story-1-dimension fires (inform — no block). INVEST checks all pass: V (happy-path scene), T (rule present; but no adversarial — T will warn), E (scenes non-empty, world_effects declared), S (1 scene).

Note: invest.t-no-adversarial also fires since there's no adversarial scene.

## The Journey

Test fixture — not evaluated for prose quality.

## How We Know It Worked

Test fixture — not evaluated for prose quality.

## Where It Can Go Wrong

Test fixture — not evaluated for prose quality.

## Connections

Self-contained.
