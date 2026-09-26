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

# Story: Untestable Story (retired contrasts_with)

Story whose only *participating* scene is happy-path-only. Its
`contrasts_with` points at a deprecated scene carrying
`coverage_role: adversarial`, but a retired node cannot satisfy INVEST T
(BUG-C10) — invest.t-no-adversarial must still warn.

## The Journey

Test fixture — not evaluated for prose quality.

## How We Know It Worked

Test fixture — not evaluated for prose quality.

## Where It Can Go Wrong

Test fixture — not evaluated for prose quality.

## Connections

Self-contained.
