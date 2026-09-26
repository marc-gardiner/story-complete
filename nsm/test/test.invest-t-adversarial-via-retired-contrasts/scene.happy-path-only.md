```json
{
  "id": "scene.happy-path-only",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "test",
  "primary_character": "character.test-character",
  "location": "location.test-location",
  "object": "object.test-object",
  "scene_type": "happy-path",
  "connections": {
    "follows_from": [],
    "leads_to": [],
    "contrasts_with": ["scene.retired-adversarial"]
  }
}
```

# Scene: Happy Path Only

Only *participating* scene in the story. Its `contrasts_with` points at a
`deprecated` scene carrying `coverage_role: adversarial` — that must not count
as real adversarial coverage (BUG-C10). invest.t-no-adversarial should still
warn.

## Setup

Test fixture — not evaluated for prose quality.

## The Interaction

Test fixture — not evaluated for prose quality.

## Expected Outcomes

- The scene completes successfully.

## When It Goes Wrong

N/A — the story's only adversarial coverage is via a retired contrasts_with
target, which must not count.

## World Change

No world change.

## Connections

`contrasts_with: [scene.retired-adversarial]` — a retired scene, so this must not
satisfy INVEST T.
