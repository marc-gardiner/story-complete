```json
{
  "id": "scene.list-context-refs",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "fixture",
  "primary_character": "character.nobody",
  "location": "location.nowhere",
  "object": "object.nothing",
  "context_refs": ["persona"]
}
```

# Scene: list-valued context_refs

`context_refs` is a list, not an object mapping an alias to a node ID. {{persona.name}}
