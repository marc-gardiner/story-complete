```json
{
  "id": "story.list-character",
  "type": "story",
  "version": "1.0",
  "status": "active",
  "owned_by": "fixture",
  "character": ["character.nobody"],
  "scenes": []
}
```

# Story: list-valued character

`character` is a list, not a single node ID. `_p2_check_story_refs` indexes `nodes`
with this raw value, so an unguarded list crashed Pass 2 with an unhashable-type
TypeError (BUG-C06) before BR-S23 was extended to cover this field.
