```json
{
  "id": "scene.retired-adversarial",
  "type": "scene",
  "version": "1.0",
  "status": "deprecated",
  "owned_by": "test",
  "primary_character": "character.test-character",
  "location": "location.test-location",
  "object": "object.test-object",
  "coverage_role": "adversarial",
  "connections": {
    "follows_from": [],
    "leads_to": [],
    "contrasts_with": []
  }
}
```

# Scene: Retired Adversarial

Deprecated (retired) scene declaring `coverage_role: adversarial`. Referenced
only via `scene.happy-path-only`'s `contrasts_with` — a non-participating node
does not satisfy anything still live (`nsm/_participation.py`), so this must
not count toward INVEST T's adversarial-coverage check.

## Setup

Test fixture — not evaluated for prose quality.

## The Interaction

Test fixture — not evaluated for prose quality.

## Expected Outcomes

- Retired — not evaluated.

## When It Goes Wrong

N/A — retired fixture scene.

## World Change

No world change.
