```json
{
  "id": "story.test-story",
  "type": "story",
  "version": "1.0",
  "status": "active",
  "owned_by": "test-harness",
  "character": "character.support-char",
  "scenes": [
    "scene.scene-b"
  ],
  "tags": [
    "test-corpus"
  ],
  "connections": {
    "follows_from": [],
    "leads_to": [],
    "contrasts_with": [],
    "foreshadows": []
  }
}
```

# Story: Test Story (Test Fixture)

This story's `scenes[]` contains only `scene.scene-b`. It does NOT contain `scene.scene-a`, even though `scene.scene-a` exists as a file in this fixture.

This is the fixture condition. `scene.scene-b` has a precondition sourced from `scene.scene-a`, but because `scene.scene-a` is not in the story chain, Pass 3 must flag the precondition as orphaned and block.

## The Journey
Test fixture — not evaluated for prose quality.

## How We Know It Worked
Test fixture.

## Where It Can Go Wrong
Test fixture.

## Connections
Test fixture.
