```json
{
  "id": "scene.duplicate-outcome-id",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "fixture",
  "primary_character": "character.fixture-actor",
  "location": "location.fixture-place",
  "object": "object.fixture-thing",
  "expected_outcomes": [
    { "id": "scene.duplicate-outcome-id/o1", "outcome": "the first outcome" },
    { "id": "scene.duplicate-outcome-id/o1", "outcome": "a second, distinct outcome reusing the first outcome's id" }
  ]
}
```

# Scene: Duplicate Outcome ID

Both `expected_outcomes[]` entries carry the id `scene.duplicate-outcome-id/o1`. The
stable outcome ID is a join key, so a collision makes coverage ambiguous — which outcome
did a test carrying that ID cover? Pass 1 must block at the colliding entry, naming
`expected_outcomes[1].id`.
