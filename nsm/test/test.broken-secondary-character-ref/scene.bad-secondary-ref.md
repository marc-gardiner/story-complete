```json
{
  "id": "scene.bad-secondary-ref",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "test-harness",
  "primary_character": "character.primary-char",
  "secondary_characters": ["character.nonexistent-secondary"],
  "location": "location.test-loc",
  "object": "object.test-obj",
  "tags": ["test-corpus"],
  "connections": {
    "follows_from": [],
    "leads_to": [],
    "contrasts_with": [],
    "rules_in_effect": []
  }
}
```

# Scene: Broken Secondary Character Reference (Test Fixture)

This node intentionally references `character.nonexistent-secondary` in its
`secondary_characters[]` list. No node file with that id exists in this fixture
directory. Pass 2 must block with a broken reference error on `secondary_characters`.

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
