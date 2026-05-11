```json
{
  "id": "story.test-story",
  "type": "story",
  "version": "1.0",
  "status": "active",
  "owned_by": "test",
  "character": "character.test-character",
  "scenes": [
    "scene.producing-scene",
    "scene.consuming-scene"
  ],
  "entry_conditions": [],
  "world_effects": []
}
```

# Story: Test — World Change Outcome Resolvable

Source scene declares world_change with outcome "state-x". Consuming scene references { source, outcome: "state-x" }. Pass 3 should resolve the typed precondition successfully.
