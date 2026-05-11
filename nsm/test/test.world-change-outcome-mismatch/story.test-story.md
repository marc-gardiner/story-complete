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

# Story: Test — World Change Outcome Mismatch

Source scene declares world_change with outcome "state-x". Consuming scene references { source, outcome: "state-y" } — which does NOT appear in the source's world_change array. Pass 3 should block on typed_precondition_outcome_resolvable.
