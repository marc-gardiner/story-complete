```json
{
  "id": "story.test-story",
  "type": "story",
  "version": "1.0",
  "status": "active",
  "owned_by": "test-harness",
  "tags": [
    "test-corpus"
  ],
  "character": "character.test-char",
  "scenes": [
    "scene.source-scene",
    "scene.consumer-scene"
  ]
}
```

Test fixture — not evaluated for prose quality.

The story contains scene.source-scene (v1.1) before scene.consumer-scene (v1.0)
in the scenes array, so the orphaned-precondition check (3.4) passes — the source
IS in prior scenes. But the milestone forward-coherence check (3.13) still warns
because the source ships in a later milestone than the consumer.

## The Journey
Test fixture story — milestone ordering violation under test.

## How We Know It Worked
Pass 3 emits milestone.forward-coherence warn on scene.consumer-scene.

## Where It Can Go Wrong
The check fires even when the source appears earlier in the scenes array.

## Connections
