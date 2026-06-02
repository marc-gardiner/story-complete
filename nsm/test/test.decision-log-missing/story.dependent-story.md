```json
{
  "id": "story.dependent-story",
  "type": "story",
  "version": "1.0",
  "status": "active",
  "scenes": [
    "scene.second-scene"
  ],
  "world_effects": [
    "second-story-complete"
  ],
  "connections": {
    "follows_from": [
      "story.prior-story"
    ]
  },
  "owned_by": "test-harness",
  "tags": [
    "test-corpus"
  ],
  "character": "character.test-character"
}
```

Story with a follows_from connection and no decision_log. The decision_log inform should fire
because the scope-narrowing dependency has no documented rationale.
