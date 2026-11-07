```json
{
  "id": "story.paths-story",
  "type": "story",
  "version": "1.0",
  "status": "active",
  "owned_by": "test-harness",
  "story_type": "core-journey",
  "tags": [
    "test-corpus"
  ],
  "scenes": [
    "scene.choose-route",
    "scene.route-a",
    "scene.route-b"
  ],
  "world_effects": [
    "the character reaches the goal by one of two routes"
  ],
  "connections": {
    "follows_from": [],
    "leads_to": []
  },
  "character": "character.test-character"
}
```

# Story: Paths Story (Test Fixture)

Story whose first scene once forked; one route is now retired. The retired scene is still listed in scenes[], so only the participation check keeps it from counting as a path: the SPIDR P dimension must not fire.

## Setup
Test fixture — not evaluated for prose quality.

## Story Arc
Test fixture.

## Resolution
Test fixture.
