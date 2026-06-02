```json
{
  "id": "story.story-b",
  "type": "story",
  "version": "1.0",
  "status": "active",
  "owned_by": "test",
  "character": "character.user",
  "scenes": [
    "scene.blocked-scene"
  ],
  "entry_conditions": [
    {
      "condition_id": "condition.trial-active",
      "condition": "user must still be within their trial period"
    }
  ],
  "connections": {
    "leads_to": [],
    "follows_from": [
      "story.story-a"
    ]
  }
}
```

# Story: Story B (test fixture)

Requires condition.trial-active as an entry condition. But story.story-a
(which this story follows_from) permanently closes that condition via
scene.closing-scene's world_change[].closes. Pass 3 must block.
