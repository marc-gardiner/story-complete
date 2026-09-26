```json
{
  "id": "story.retired-with-effects",
  "type": "story",
  "version": "1.0",
  "status": "deprecated",
  "owned_by": "test-harness",
  "character": "character.test-character",
  "story_type": "core-journey",
  "scenes": ["scene.happy", "scene.adversarial"],
  "tags": ["test-corpus"],
  "world_effects": ["a stale effect from before this story retired"],
  "connections": {
    "follows_from": [],
    "leads_to": [],
    "foreshadows": []
  }
}
```

# Story: Retired With Effects (Test Fixture)

Deprecated (retired) story that still declares `world_effects` from before it
was retired. A non-participating story must not count toward "does some story
in this arc declare world_effects?" (BUG-C11) — only story.live-no-effects, the
arc's one live story, decides whether DEEP-E fires.

## The Journey

Test fixture — not evaluated for prose quality.

## How We Know It Worked

Test fixture — not evaluated for prose quality.

## Where It Can Go Wrong

Test fixture — not evaluated for prose quality.

## Connections

No inter-arc follows_from — intentional for this fixture.
