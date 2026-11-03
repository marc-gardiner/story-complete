```json
{
  "id": "story.producer",
  "type": "story",
  "version": "1.0",
  "status": "active",
  "owned_by": "test",
  "character": "character.c",
  "scenes": [
    "scene.producer"
  ],
  "connections": {
    "leads_to": [
      "story.missing-source",
      "story.stub-source",
      "story.undeclared-outcome",
      "story.resolves",
      "story.condition-source",
      "story.prose-entry"
    ]
  }
}
```

# Story: Producer

Runs first; every gated story follows it.
