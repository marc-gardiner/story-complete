```json
{
  "id": "story.test-story",
  "type": "story",
  "version": "1.0",
  "status": "active",
  "owned_by": "test",
  "character": "character.nonexistent",
  "connections": {},
  "story_type": "core-journey",
  "scenes": []
}
```

# Story: Test Story (broken character ref fixture)

story.character points to "character.nonexistent" which does not exist in the
universe. Pass 2 must block with a missing reference failure on the character field.
