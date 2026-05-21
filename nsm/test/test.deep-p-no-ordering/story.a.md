```json
{
  "id": "story.a",
  "type": "story",
  "version": "1.0",
  "status": "active",
  "owned_by": "test-harness",
  "character": "character.test-character",
  "story_type": "core-journey",
  "scenes": ["scene.happy", "scene.adversarial"],
  "world_effects": ["outcome a"],
  "tags": ["test-corpus"],
  "connections": {
    "follows_from": [],
    "leads_to": [],
    "foreshadows": []
  }
}
```

# Story: A (Test Fixture)

Active story with world_effects and no follows_from to story.b.
Absence of inter-arc ordering triggers deep.p-no-ordering on the arc.

## The Journey

Test fixture — not evaluated for prose quality.

## How We Know It Worked

Test fixture — not evaluated for prose quality.

## Where It Can Go Wrong

Test fixture — not evaluated for prose quality.

## Connections

No inter-arc follows_from — intentional for this fixture.
