```json
{
  "id": "scene.scene-a",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "test",
  "primary_character": "character.user",
  "location": "location.home",
  "object": "object.widget",
  "connections": {
    "follows_from": ["scene.nonexistent"]
  }
}
```

# Scene: Scene A (test fixture)

connections.follows_from references "scene.nonexistent" which does not exist in the
universe. Pass 2 must block on the broken connection reference.
