```json
{
  "id": "story.downstream-story",
  "type": "story",
  "version": "1.0",
  "status": "active",
  "owned_by": "test-harness",
  "character": "character.support-char",
  "scenes": ["scene.consumer-scene"],
  "decision_log": ["follows_from story.upstream-story: the consumer scene requires state-x, which only the upstream story produces — a state dependency, not a sequencing preference."],
  "tags": ["test-corpus"],
  "connections": {"follows_from": ["story.upstream-story"], "leads_to": [], "contrasts_with": [], "foreshadows": []}
}
```

# Story: Downstream Story (Test Fixture)

Declares `follows_from: [story.upstream-story]`, which would resolve in a continuous
universe. This universe is episodic, so stories may not depend on each other's outcomes and
Pass 3 must still block.

## The Journey
Test fixture — not evaluated for prose quality.

## How We Know It Worked
Test fixture.

## Where It Can Go Wrong
Test fixture.
