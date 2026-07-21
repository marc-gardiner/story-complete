```json
{
  "id": "story.downstream-story",
  "type": "story",
  "version": "1.0",
  "status": "active",
  "owned_by": "test-harness",
  "character": "character.support-char",
  "scenes": ["scene.consumer-scene"],
  "tags": ["test-corpus"],
  "connections": {"follows_from": [], "leads_to": [], "contrasts_with": [], "foreshadows": []}
}
```

# Story: Downstream Story (Test Fixture)

Declares **no** `follows_from`. Nothing in the graph says the upstream story runs
first, so the precondition cannot resolve and Pass 3 must block — naming the missing edge
as the fix.

## The Journey
Test fixture — not evaluated for prose quality.

## How We Know It Worked
Test fixture.

## Where It Can Go Wrong
Test fixture.
