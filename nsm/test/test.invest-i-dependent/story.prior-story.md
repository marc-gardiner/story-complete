```json
{
  "id": "story.prior-story",
  "type": "story",
  "version": "1.0",
  "status": "active",
  "owned_by": "test",
  "character": "character.test-character",
  "scenes": [
    "scene.happy-path-scene"
  ],
  "world_effects": [
    "prior story completed"
  ],
  "connections": {
    "follows_from": [],
    "leads_to": [],
    "foreshadows": []
  }
}
```

# Story: Prior Story

Support node — provides a valid target for story.dependent-story's follows_from reference. Pass 2 resolves. The I-criterion warn fires on story.dependent-story because its follows_from is non-empty.

## The Journey

Test fixture — support node.

## How We Know It Worked

Test fixture — support node.

## Where It Can Go Wrong

Test fixture — support node.

## Connections

Self-contained.
