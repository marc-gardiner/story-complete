```json
{
  "id": "scene.broken-loc-ref",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "test-harness",
  "primary_character": "character.support-char",
  "location": "location.nonexistent",
  "object": "object.support-obj",
  "tags": ["test-corpus"],
  "connections": {
    "follows_from": [],
    "leads_to": [],
    "contrasts_with": [],
    "rules_in_effect": []
  }
}
```

# Scene: Broken Location Reference (Test Fixture)

This node intentionally references `location.nonexistent` as its `location`. No node file with that id exists in this fixture directory. Pass 2 must block with a broken reference error on the `location` field.

## Setup
Test fixture — not evaluated for prose quality.

## The Interaction
Test fixture.

## Expected Outcomes
- Test fixture outcome.

## When It Goes Wrong
Test fixture.

## World Change
Test fixture.

## Connections
Test fixture.
