```json
{
  "id": "scene.closing-scene",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "test",
  "primary_character": "character.user",
  "location": "location.home",
  "object": "object.widget",
  "scene_type": [
    "happy-path",
    "threshold",
    "resolution",
    "adversarial"
  ],
  "pass_threshold": 0.8,
  "world_change": [
    {
      "id": "trial-ended",
      "description": "The user's trial period has ended",
      "closes": "condition.trial-active"
    }
  ],
  "connections": {}
}
```

# Scene: Closing Scene (test fixture)

This scene permanently closes condition.trial-active via world_change[].closes.
Any story that requires condition.trial-active as an entry condition cannot run
after this scene has executed.
