```json
{
  "id": "story.active-story",
  "type": "story",
  "version": "1.0",
  "status": "active",
  "owned_by": "test-harness",
  "character": "character.support-char",
  "scenes": [],
  "tags": [
    "test-corpus"
  ],
  "connections": {
    "follows_from": [],
    "leads_to": [],
    "contrasts_with": [],
    "foreshadows": [
      "story.future-story"
    ]
  }
}
```

# Story: Active Story (Test Fixture)

This active story foreshadows `story.future-story`, which has `status: stub`. Pass 2 must emit a warning (not a block) — foreshadows references to stub nodes are permitted.

## The Journey
Test fixture — not evaluated for prose quality.

## How We Know It Worked
Test fixture.

## Where It Can Go Wrong
Test fixture.

## Connections
Foreshadows: `story.future-story` (stub).
