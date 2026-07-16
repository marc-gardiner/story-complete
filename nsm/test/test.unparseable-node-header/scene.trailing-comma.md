```json
{
  "id": "scene.trailing-comma",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "test",
  "primary_character": "character.test-character",
  "location": "location.test-location",
  "object": "object.test-object",,
}
```

# Scene: Trailing Comma

One trailing comma in the JSON header — the typo an author actually makes.

This file is named `scene.*`, so the naming convention declares it a node and its
header must parse. It does not. Before BR-S18 this file was dropped by the loader
and the universe reported clean: the scene did not exist to the validator, and the
author who had just written it was told everything was fine.
