```json
{
  "id": "scene.malformed-outcome-id",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "fixture",
  "primary_character": "character.fixture-actor",
  "location": "location.fixture-place",
  "object": "object.fixture-thing",
  "expected_outcomes": [
    { "id": "not-the-right-shape", "outcome": "an outcome whose id does not carry the scene prefix and the o-number" }
  ]
}
```

# Scene: Malformed Outcome ID

The defect BR-S20 exists to catch. This scene declares an `expected_outcomes[]` entry
whose `id` is `not-the-right-shape` — it is not of the form `scene.malformed-outcome-id/o{n}`.
The stable outcome ID is the join key every Marionette capability reads, so a malformed
key would silently produce the wrong coverage or delta answer downstream. Pass 1 must
block, naming the field `expected_outcomes[0].id`.
