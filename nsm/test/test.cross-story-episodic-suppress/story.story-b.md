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

Same shape as test.cross-story-unreachable: sourced entry conditions with no predecessor.
But in an episodic-comedy universe the cross-story coherence check is suppressed
(coherence_model: episodic) — Pass 3 must pass cleanly.
