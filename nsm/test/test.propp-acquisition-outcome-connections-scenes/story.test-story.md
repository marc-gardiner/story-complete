```json
{
  "id": "story.test-story",
  "type": "story",
  "version": "1.0",
  "status": "active",
  "story_type": "core-journey",
  "owned_by": "test-harness",
  "tags": ["test-corpus"],
  "character": "character.test-character",
  "scenes": [],
  "connections": {
    "scenes": ["scene.test-signal", "scene.test-adversarial-explain"]
  },
  "world_effects": ["the primary value signal is delivered"]
}
```

# Story: Test Story (connections.scenes shape)

A core-journey story whose scene list is declared under `connections.scenes`
rather than the top-level `scenes[]` field (an authoring convention this repo's
own `test.spidr-story-soft-block`/`-hard-block` fixtures also use). Its one
scene declares a signal outcome, so propp.acquisition-outcome-required must
not fire — before BUG-C09's fix, B3c read the raw `scenes` field directly and
never saw this scene, producing a false positive.

Test fixture — not evaluated for prose quality.
