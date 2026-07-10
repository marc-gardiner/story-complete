```json
{
  "id": "scene.bad-coverage-role",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "test",
  "primary_character": "character.test-character",
  "location": "location.test-location",
  "object": "object.test-object",
  "scene_type": "standard",
  "coverage_role": "sunny-path",
  "connections": {
    "follows_from": [],
    "leads_to": [],
    "contrasts_with": []
  }
}
```

# Scene: Bad Coverage Role

Declares `coverage_role: "sunny-path"`, which is not in the schema enum (happy-path, adversarial, edge-case, discovery, decision). Pass 1 must block (BR-S16).

## Setup

Test fixture — not evaluated for prose quality.

## The Interaction

Test fixture — not evaluated for prose quality.

## Expected Outcomes

- Not reached — Pass 1 blocks. `severity: blocking`

## When It Goes Wrong

The invalid enum value is the condition under test.

## World Change

No world change.

## Connections

Self-contained.
