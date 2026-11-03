```json
{
  "id": "story.upstream-story",
  "type": "story",
  "version": "1.0",
  "status": "active",
  "owned_by": "test-harness",
  "character": "character.support-char",
  "scenes": ["scene.upstream-scene"],
  "decision_log": ["follows_from story.downstream-story: deliberately circular for this fixture."],
  "tags": ["test-corpus"],
  "connections": {"follows_from": ["story.downstream-story"], "leads_to": [], "contrasts_with": [], "foreshadows": []}
}
```

# Story: Upstream Story (Test Fixture)

Contains the scene that produces `state-x`. Declares `follows_from: [story.downstream-story]`,
which closes a loop with the downstream story's `follows_from: [story.upstream-story]`.
Neither story can come first, so Pass 3 must block (BR-I2).

## The Journey
Test fixture — not evaluated for prose quality.

## How We Know It Worked
Test fixture.

## Where It Can Go Wrong
Test fixture.
