```json
{
  "id": "story.story-b",
  "type": "story",
  "version": "1.0",
  "status": "active",
  "owned_by": "test",
  "character": "character.user",
  "scenes": [
    "scene.step-two"
  ],
  "entry_conditions": [
    {
      "source": "object.widget",
      "condition": "user has completed step one"
    }
  ],
  "connections": {
    "leads_to": [],
    "follows_from": []
  }
}
```

# Story: Story B (test fixture)

This story has a sourced entry condition referencing object.widget but declares no predecessor
story (no follows_from story, no other story leads_to it). Pass 3 must warn: the required world
state has no producer in the story graph.
