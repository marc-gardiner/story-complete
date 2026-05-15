```json
{
  "id": "scene.test-scene",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "test",
  "primary_character": "character.user",
  "location": "location.home",
  "object": "object.widget",
  "pass_threshold": 1.5,
  "connections": {}
}
```

# Scene: Test Scene (invalid pass_threshold fixture)

Scene with pass_threshold: 1.5 which exceeds the allowed range [0.0, 1.0].
Pass 1 must block. Pass 2 and 3 are skipped because Pass 1 fails.
