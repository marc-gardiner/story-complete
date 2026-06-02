```json
{
  "id": "story.active-story",
  "type": "story",
  "version": "1.0",
  "status": "active",
  "owned_by": "test-harness",
  "character": "character.support-char",
  "scenes": [
    "scene.stub-scene"
  ],
  "tags": [
    "test-corpus"
  ],
  "connections": {
    "follows_from": [],
    "leads_to": [],
    "contrasts_with": [],
    "foreshadows": []
  },
  "story_type": "core-journey"
}
```

# Story: Active Story (Test Fixture)

This story has `status: active` and includes `scene.stub-scene` in its `scenes[]`. Because a stub scene appears in an active story's scene list, Pass 2 must block. A story cannot reach `active` status while any of its declared scenes are stubs.

## The Journey
Test fixture — not evaluated for prose quality.

## How We Know It Worked
Test fixture.

## Where It Can Go Wrong
Test fixture.

## Connections
Test fixture.
