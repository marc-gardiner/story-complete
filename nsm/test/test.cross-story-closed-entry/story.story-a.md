```json
{
  "id": "story.story-a",
  "type": "story",
  "version": "1.0",
  "status": "active",
  "owned_by": "test",
  "character": "character.user",
  "scenes": [
    "scene.closing-scene"
  ],
  "connections": {
    "leads_to": [
      "story.story-b"
    ],
    "follows_from": []
  }
}
```

# Story: Story A (test fixture)

Contains scene.closing-scene which permanently closes condition.trial-active.
Leads to story.story-b, which incorrectly requires condition.trial-active.
