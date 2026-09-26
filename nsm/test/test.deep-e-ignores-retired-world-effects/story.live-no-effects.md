```json
{
  "id": "story.live-no-effects",
  "type": "story",
  "version": "1.0",
  "status": "active",
  "owned_by": "test-harness",
  "character": "character.test-character",
  "story_type": "core-journey",
  "scenes": ["scene.happy", "scene.adversarial"],
  "tags": ["test-corpus"],
  "connections": {
    "follows_from": [],
    "leads_to": [],
    "foreshadows": []
  }
}
```

# Story: Live No Effects (Test Fixture)

The arc's only live (active) story, and it declares no `world_effects`. DEEP-E
must still fire on the strength of this story alone — the retired sibling's
stale `world_effects` must not mask it (BUG-C11).

## The Journey

Test fixture — not evaluated for prose quality.

## How We Know It Worked

Test fixture — not evaluated for prose quality.

## Where It Can Go Wrong

Test fixture — not evaluated for prose quality.

## Connections

No inter-arc follows_from — intentional for this fixture.
