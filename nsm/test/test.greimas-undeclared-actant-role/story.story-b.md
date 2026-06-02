```json
{
  "id": "story.story-b",
  "type": "story",
  "version": "1.0",
  "status": "active",
  "owned_by": "test-harness",
  "tags": [
    "test-corpus"
  ],
  "scenes": [
    "scene.test-scene"
  ],
  "character": "character.test-character"
}
```
# Story: Story B

Story that contains `scene.test-scene`. The scene references `rule.test-rule-a`, which
declares `actant_roles` for `story.story-a` only — making `story.story-b` absent from
the actant_roles map.

Test fixture — not evaluated for prose quality.
