```json
{
  "id": "scene.invented-vocabulary",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "test",
  "primary_character": "character.tester",
  "location": "location.testbed",
  "object": "object.widget",
  "scene_type": "standard",
  "prominence": "high",
  "world_change": [
    {
      "id": "thing-shown",
      "description": "The character is shown a result",
      "outcome_type": "information-disclosed"
    },
    {
      "id": "thing-recorded",
      "description": "The result is written to the record",
      "outcome_type": "state"
    },
    {
      "id": "thing-confirmed",
      "description": "The record is confirmed to hold",
      "outcome_type": "verification"
    }
  ]
}
```

# Scene: Invented Vocabulary (test fixture)

Every value in this scene is plausible, and three of them are illegal. Pass 1 must block
on each (BR-S17).

`prominence: "high"` — the declared vocabulary is `[minor, moderate, major]`. `high` is
from a parallel vocabulary (`low | medium | high`) that a real spec repo used on 79 of its
105 scenes without a single warning, because nothing checked the field.

`outcome_type: "information-disclosed"` — the declared vocabulary is
`[signal, explanation, state-change, verification]`. This was an invented synonym for
`signal`, found on 6 outcomes in a universe that validated clean. Because it was never
recognised as a signal, `cov.signal-reaction-symmetry` never fired for it, and a whole
class of finding was invisible. The value was not merely unchecked — it silently disabled
a check that was reported as passing.

`outcome_type: "state"` — the same failure, found in Story Complete's own
`curse-of-strahd` universe on 12 outcomes. The legal value is `state-change`.

`outcome_type: "verification"` on the third outcome is legal, and is here to prove the
element-wise walk reports only the offending entries in `world_change[]` rather than
condemning the whole list.
