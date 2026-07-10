```json
{
  "id": "story.covered-story",
  "type": "story",
  "version": "1.0",
  "status": "active",
  "owned_by": "test",
  "character": "character.test-character",
  "story_type": "core-journey",
  "scenes": ["scene.success-path", "scene.failure-path"],
  "world_effects": ["character has completed the covered journey"],
  "connections": {
    "follows_from": [],
    "leads_to": [],
    "foreshadows": []
  }
}
```

# Story: Covered Story

Story whose scenes declare only structural scene_type values (standard) plus explicit coverage_role fields: one happy-path, one adversarial. INVEST V and T must both pass — proving coverage_role satisfies the checks without the deprecated compound scene_type convention (BR-IV2, BR-IV6).

## The Journey

Test fixture — not evaluated for prose quality.

## How We Know It Worked

Test fixture — not evaluated for prose quality.

## Where It Can Go Wrong

Test fixture — not evaluated for prose quality.

## Connections

Self-contained.
