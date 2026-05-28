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
  "scenes": ["scene.test-happy", "scene.test-adversarial"],
  "world_effects": ["character has experienced the core journey"]
}
```

# Story: Test Story

A core-journey story in a product-spec universe. Contains scene.test-happy
(outcome_type: state-change) and scene.test-adversarial (no world_change) —
neither scene declares an outcome_type: signal. The absence of a signal outcome
in a core-journey story triggers propp.acquisition-outcome-required warn.

Test fixture — not evaluated for prose quality.
