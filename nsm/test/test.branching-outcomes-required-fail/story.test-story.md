```json
{
  "id": "story.test-story",
  "type": "story",
  "version": "1.0",
  "status": "active",
  "owned_by": "test",
  "character": "character.test-character",
  "story_type": "core-journey",
  "scenes": ["scene.fork-scene", "scene.resolved", "scene.unresolved"],
  "world_effects": ["issue triage was attempted; outcome is either resolved or unresolved"],
  "connections": {
    "follows_from": [],
    "leads_to": [],
    "foreshadows": []
  }
}
```

# Story: Test Story

Story containing the fork scene. The fork scene has leads_to pointing to two terminals
but declares only one world_change outcome — this violates branching.outcomes-required
in maintenance-service genre.

## The Journey

Test fixture — not evaluated for prose quality.

## How We Know It Worked

Test fixture — not evaluated for prose quality.

## Where It Can Go Wrong

Test fixture — not evaluated for prose quality.
