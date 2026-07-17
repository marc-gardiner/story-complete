```json
{
  "id": "scene.death-house-entry",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "primary_character": "character.adventuring-party",
  "location": "location.death-house",
  "object": "object.death-house-haunting",
  "scene_type": "threshold",
  "prominence": "major",
  "pass_threshold": 0.85,
  "preconditions": [
    "The party has arrived at the village of Barovia"
  ],
  "world_change": [
    {
      "id": "death-house-entered",
      "description": "The party is inside Death House and cannot leave until they complete the ritual or find another exit"
    }
  ],
  "secondary_characters": [
    "character.rose-and-thorn"
  ],
  "character_state": {
    "emotional": "curious",
    "expectation": "The children seem genuinely afraid \u2014 helping them feels like a simple, human act of decency in an otherwise overwhelming land",
    "fear": "That what awaits inside is far worse than the mist-shrouded street outside"
  },
  "character_state_after": {
    "emotional": "uneasy",
    "shift": "The door has closed. The street is gone. The party understands they have stepped into something they cannot simply step back out of"
  },
  "expected_outcomes": [
    {
      "id": "scene.death-house-entry/o1",
      "outcome": "The party enters Death House and discovers the doors will not permit easy exit"
    },
    {
      "id": "scene.death-house-entry/o2",
      "outcome": "The party meets Rose and Thorn and accepts, at least provisionally, their account of a monster in the basement"
    },
    {
      "id": "scene.death-house-entry/o3",
      "outcome": "At least one party member notices that Rose and Thorn cast no shadows and leave no footprints in the dust"
    }
  ],
  "connections": {
    "follows_from": [
      "scene.village-of-barovia-arrival"
    ],
    "leads_to": [
      "scene.death-house-attic"
    ],
    "contrasts_with": [],
    "rules_in_effect": [
      "rule.eternal-curse"
    ]
  },
  "tags": [
    "curse-of-strahd",
    "death-house",
    "threshold",
    "horror"
  ]
}
```

# Scene: Death House Entry

## Setup

Two small children stand in the fog at the edge of the road — a girl of perhaps ten and a boy somewhat younger. They are pale, dressed in clothes that look decades out of fashion, and their eyes are enormous with a grief that seems too large for children to carry. The girl speaks first: she says their names are Rose and Thorn, and something terrible is in their house. They do not know where their parents are. They are frightened. They ask, with a child's terrible sincerity, whether the party will help them. Behind the children, the mist thickens across every other road out of the village. The only clear path leads to the house at their backs: a tall, silent townhouse with dark windows and a door that stands just slightly ajar.

## The Interaction

Rose does most of the talking. She describes a monster in the basement — something that frightens even their parents. She says their parents have not come upstairs in a long time. Thorn does not speak; he watches the party with the patient, unblinking attention of someone who already knows how this ends. If the party asks questions, Rose answers carefully, technically truthfully, omitting what she knows will make them turn away. She does not mention that she and her brother are dead. She does not mention the cult.

As the party steps through the front door, the atmosphere changes immediately. The air inside is cold in a way that has nothing to do with temperature. The door swings shut behind them with a soft, final click. When a party member tries the handle, it turns — but the door does not open. The house has accepted them.

Rose and Thorn lead the party through the ground floor with the proprietary ease of children in their own home. They point out the dining room, the study, the staircase. They are helpful, attentive, and entirely dead.

## Expected Outcomes

- **Severity: blocking** — The party enters Death House and discovers the doors will not permit easy exit
- **Severity: blocking** — The party meets Rose and Thorn and accepts, at least provisionally, their account of a monster in the basement
- **Severity: warning** — At least one party member notices that Rose and Thorn cast no shadows and leave no footprints in the dust

## When It Goes Wrong

If the party refuses to enter, the mist rolls in from every direction, herding them toward the door. Animals refuse to pass the threshold in either direction; horses rear and bolt. The pressure is never violent — Death House does not drag anyone in. It merely arranges the world so that going in becomes the only sensible option.

If the party attacks the children immediately upon noticing their ghostly nature, Rose and Thorn dissolve into mist and reappear at the top of the staircase. The house does not allow them to be destroyed here. The children's faces show not fear but something closer to resignation: they have watched this before.

If the party splits up immediately upon entering, the house separates them further — doors lead to unexpected rooms, staircases arrive on the wrong floor, and the separated members hear each other's voices from directions that cannot be correct.

## World Change

The party has crossed a threshold that cannot be uncrossed without completing what the house demands. Death House is not merely a location — it is a lesson, and Barovia is the teacher. The mists at every exit and the sealed front door make the situation viscerally clear: in Barovia, the land itself has opinions about where people go and when they leave.

## Connections

Follows from: `scene.village-of-barovia-arrival`

Leads to: `scene.death-house-attic` (the party moves deeper into the house)

Objects involved: `object.curse-boundary` (the house itself is a manifestation of the curse that holds Barovia)

Rules in effect: `rule.eternal-curse` (the boundary properties of the curse are active at the house's perimeter)
