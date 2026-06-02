```json
{
  "id": "story.test-story",
  "type": "story",
  "version": "1.0",
  "status": "active",
  "owned_by": "test-harness",
  "tags": [
    "test-corpus"
  ],
  "scenes": [
    "scene.signal-scene"
  ],
  "character": "character.test-character"
}
```
# Story: Test Story

Story containing only `scene.signal-scene`. The scene emits a `signal` outcome but
no scene in the story provides a paired `explanation` outcome — triggering
`cov.signal-reaction-symmetry`.

Test fixture — not evaluated for prose quality.
