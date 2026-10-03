```json
{
  "id": "scene.consumer-scene",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "test-harness",
  "tags": [
    "test-corpus"
  ],
  "primary_character": "character.test-char",
  "location": "location.test-loc",
  "object": "object.test-obj",
  "milestone": "v1",
  "preconditions": [
    {
      "source": "scene.source-scene",
      "outcome": "output-a"
    }
  ],
  "connections": {
    "follows_from": [
      "scene.source-scene"
    ]
  },
  "scene_type": [
    "threshold",
    "resolution",
    "adversarial"
  ]
}
```

Test fixture — not evaluated for prose quality.

This scene is in milestone `v1`. Its typed precondition sources from
scene.source-scene, which is in milestone `v1.0`. `v1` and `v1.0` are the same
milestone, so the source ships with the consumer and the precondition is
satisfiable. Pass 3 must NOT warn on milestone.forward-coherence (BUG-A08).

