```json
{
  "id": "scene.failing-scene",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "primary_character": "character.test-character",
  "location": "location.test-location",
  "object": "object.test-object",
  "scene_type": [
    "happy-path",
    "threshold",
    "resolution",
    "adversarial"
  ],
  "world_change": [
    {
      "id": "failing-outcome"
    }
  ],
  "connections": {
    "follows_from": [
      "scene.root-scene"
    ]
  },
  "owned_by": "test-harness",
  "tags": [
    "test-corpus"
  ]
}
```

Test fixture — not evaluated for prose quality. This scene follows_from scene.root-scene.
The eval_result node references this scene and declares result: fail, triggering
the spec root-cause traversal that surfaces the chain scene.root-scene ← scene.failing-scene.
