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
    { "id": "from-second", "description": "only the second file produces this" }
  ]
}
```

# Scene: Duplicate Node ID (second file)

A copy of `scene.dup-first.md` whose prose was edited and whose `id` was not. It comes
later in path order, so it is the one Pass 1 blocks on, naming both files.
