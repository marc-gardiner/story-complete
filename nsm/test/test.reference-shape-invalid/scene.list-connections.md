```json
{
  "id": "scene.list-connections",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "fixture",
  "primary_character": "character.nobody",
  "location": "location.nowhere",
  "object": "object.nothing",
  "connections": ["not", "a", "dict"]
}
```

# Scene: list-valued connections

`connections` is a list, not an object. `_p2_check_connection_refs` calls `.get()` on
whatever it got with no shape check upstream, so an unguarded list crashed Pass 2 with
an AttributeError (BUG-C07) before BR-S23 was extended to cover this field.
