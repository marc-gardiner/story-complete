```json
{
  "id": "scene.draft-scene",
  "type": "scene",
  "version": "1.0",
  "status": "draft",
  "owned_by": "test-harness",
  "primary_character": "character.nonexistent",
  "location": "location.test-loc",
  "object": "object.test-obj",
  "connections": {
    "follows_from": [],
    "rules_in_effect": []
  }
}
```

# Scene: Draft Scene (Test Fixture)

Draft scene intentionally referencing `character.nonexistent`. Pass 2 must not block on this broken reference because the node has status: draft. This validates the CMS-model suppression: draft content may have broken references while work is in progress.

## Setup
Test fixture.

## The Interaction
Test fixture.

## Expected Outcomes
- Test fixture outcome.

## When It Goes Wrong
Test fixture.
