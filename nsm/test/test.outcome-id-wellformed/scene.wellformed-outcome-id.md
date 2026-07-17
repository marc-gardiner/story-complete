```json
{
  "id": "scene.wellformed-outcome-id",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "fixture",
  "primary_character": "character.fixture-actor",
  "location": "location.fixture-place",
  "object": "object.fixture-thing",
  "expected_outcomes": [
    { "id": "scene.wellformed-outcome-id/o1", "outcome": "the first outcome, well-formed and stamped from list order" },
    { "id": "scene.wellformed-outcome-id/o2", "outcome": "the second outcome; gaps would be legal too since IDs are stable, not positional" }
  ]
}
```

# Scene: Well-formed Outcome ID

The control that proves silence. Every `expected_outcomes[].id` here is
`scene.wellformed-outcome-id/o{n}` and unique within the scene, so BR-S20 says nothing.
The check speaks only when an ID is malformed or collides.
