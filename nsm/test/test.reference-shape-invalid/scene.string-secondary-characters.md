```json
{
  "id": "scene.string-secondary-characters",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "fixture",
  "primary_character": "character.nobody",
  "location": "location.nowhere",
  "object": "object.nothing",
  "secondary_characters": "character.carol"
}
```

# Scene: string-valued secondary_characters

`secondary_characters` is a bare string, not a list. Before BR-S23 checked this
field's own shape unconditionally, the check only ran `if isinstance(secondary,
list)`, so a bare string skipped it entirely and Pass 2 iterated the string
character by character — 11 bogus "does not exist" findings instead of one
shape violation (BUG-C08).
