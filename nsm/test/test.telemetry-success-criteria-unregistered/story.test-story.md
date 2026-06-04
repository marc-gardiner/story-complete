```json
{
  "id": "story.test-story",
  "type": "story",
  "owned_by": "test-harness",
  "version": "1.0",
  "status": "active",
  "character": "character.test-char",
  "story_type": "core-journey",
  "scenes": [
    "scene.test-scene"
  ],
  "success_criteria": [
    {
      "criterion": "user is observable as having completed the journey",
      "measurement": "telemetry",
      "event": "story.event.not.in.registry"
    }
  ],
  "world_effects": [
    "test outcome recorded"
  ],
  "connections": {
    "follows_from": []
  }
}
```

# Story: Test Story

Test fixture — not evaluated for prose quality. The story declares a
`success_criteria` entry with `measurement: telemetry` whose `event` is absent from
`nsm/meta.instrumentation-registry.yaml`. Pass 3 T2 (BR-T3) warns: the success
criterion references a telemetry event production does not emit.
