```json
{
  "id": "scene.dup-node",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "fixture",
  "primary_character": "character.fixture-actor",
  "location": "location.fixture-place",
  "object": "object.fixture-thing",
  "world_change": [
    { "id": "from-first", "description": "only the first file produces this" }
  ]
}
```

# Scene: Duplicate Node ID (first file)

The original. Its `world_change` is the part that used to disappear: of two files
declaring `scene.dup-node`, the loader kept the later one in path order and this file
left the graph with no diagnostic.
