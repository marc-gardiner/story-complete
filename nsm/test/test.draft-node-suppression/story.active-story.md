```json
{
  "id": "story.active-story",
  "type": "story",
  "version": "1.0",
  "status": "active",
  "owned_by": "test-harness",
  "character": "character.test-char",
  "story_type": "core-journey",
  "scenes": ["scene.active-scene", "scene.draft-scene"],
  "connections": {
    "follows_from": [],
    "leads_to": []
  }
}
```

# Story: Active Story (Test Fixture)

Active story referencing both an active scene and a draft scene. Pass 2 must emit a warn (not a block) for the draft scene reference. The story is deferred from Pass 3 semantic checks because it contains a draft scene.

## The Journey
Test fixture.

## How We Know It Worked
Test fixture.

## Where It Can Go Wrong
Test fixture.
