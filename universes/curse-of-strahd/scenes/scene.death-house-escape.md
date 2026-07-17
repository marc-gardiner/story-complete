```json
{
  "id": "scene.death-house-escape",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "primary_character": "character.adventuring-party",
  "location": "location.death-house",
  "object": "object.death-house-haunting",
  "scene_type": ["resolution", "happy-path"],
  "prominence": "major",
  "pass_threshold": 0.85,
  "preconditions": [
    {
      "source": "scene.death-house-attic",
      "outcome": "durst-secret-uncovered"
    }
  ],
  "world_change": [
    {
      "id": "death-house-survived",
      "description": "The party has escaped Death House and understands the stakes of Barovia at a visceral, personal level"
    }
  ],
  "secondary_characters": [],
  "character_state": {
    "emotional": "desperate",
    "expectation": "The party expects the house to release them once they face whatever waits in the ritual chamber below",
    "fear": "That the only exit requires them to become the very thing the cult was — people who sacrifice innocents to dark powers"
  },
  "character_state_after": {
    "emotional": "shaken",
    "shift": "The party is outside. They are alive. But something has shifted in how they understand survival in Barovia — it is not a clean thing, and the cost of it is visible on every face"
  },
  "expected_outcomes": [
    {
      "id": "scene.death-house-escape/o1",
      "outcome": "The party escapes Death House through the front door"
    },
    {
      "id": "scene.death-house-escape/o2",
      "outcome": "The party does not complete the sacrifice as the cult intended — they find another means of exit, however costly"
    },
    {
      "id": "scene.death-house-escape/o3",
      "outcome": "The party emerges diminished in some way: spent resources, taken wounds, or carrying a moral weight they did not have when they entered"
    }
  ],
  "connections": {
    "follows_from": [
      "scene.death-house-attic"
    ],
    "leads_to": [
      "scene.meeting-father-donavich",
      "scene.meeting-ireena-and-ismark"
    ],
    "contrasts_with": [],
    "rules_in_effect": [
      "rule.eternal-curse",
      "rule.mists-imprisonment"
    ]
  },
  "tags": ["curse-of-strahd", "death-house", "resolution", "horror", "survival"]
}
```

# Scene: Death House — Escape

## Setup

The ritual chamber in the basement is the house's heart and its demand is unambiguous. The cult built the chamber to receive a sacrifice. The creature that haunts the lowest level — a thing assembled from the suffering the cult generated over years — circles the perimeter and waits. The altar is there. The dark presence is there. The only door out is on the far side of the chamber. The party knows, from what they have read above, exactly what this place is for. Now they must decide what they are willing to do.

## The Interaction

The party has three paths through the chamber.

The first is to refuse the sacrifice entirely and fight their way past the creature and through the chamber by force. This is the most direct expression of who they are — people who do not pay dark prices — and it costs them in blood and resources. The creature is formidable. The chamber fights back. But the door on the far side can be forced.

The second is to find a workaround: a false offering, an improvised ritual that satisfies the chamber's formal requirements without actually sacrificing a person. This requires creativity and knowledge gathered from the upper floors. It works, but the house knows the difference, and it registers its dissatisfaction in the quality of the exit it provides.

The third, available only to a party that has lost a member inside the house, is that a death in the chamber fulfills the requirement. The house opens its front door with something that feels uncomfortably like gratitude.

In all cases, the escape itself is a gauntlet. The house does not release its occupants gracefully. Staircases shift. The front hallway stretches. The mist inside the house thickens to near-blindness. Rose and Thorn, if they are still present, appear at the front door and hold it open from the inside, their forms straining against something that is trying to close it. They cannot follow. They are part of the house now. They always were.

When the party finally steps onto the street, the door clicks shut behind them. From outside, the house looks exactly as it did before. Dark windows. Slightly open door. Absolute silence.

## Expected Outcomes

- **Severity: blocking** — The party escapes Death House through the front door
- **Severity: blocking** — The party does not complete the sacrifice as the cult intended — they find another means of exit, however costly
- **Severity: warning** — The party emerges diminished in some way: spent resources, taken wounds, or carrying a moral weight they did not have when they entered

## When It Goes Wrong

If the party attempts to sacrifice a willing or unwilling party member to the altar, the sacrifice is accepted and the house opens immediately — but this outcome marks the party in ways that Barovia will notice. Subsequent interactions with figures who can sense alignment or intention will be colored by this choice.

If the party is wiped out in the chamber, the house adds them to its collection. It will display them to the next group of travelers who enters, using their forms as new guides, with patient eyes and too-careful answers.

If the party escapes without engaging the chamber at all — having found a structural exit they missed earlier — the house registers this as an incomplete transaction. Small, unpleasant things begin to follow them through Barovia: a figure glimpsed at the edge of the mist, cold spots in warm rooms, the distant sound of children singing.

## World Change

The party has survived Barovia's first true test. They entered a place that wanted something from them and came out the other side without fully paying the price it demanded. They know now, in a way they could not have known from stories alone, what Barovia is: a land where the darkness has teeth and the exits are never simple. Every subsequent choice in this campaign will be made by people who have been inside Death House.

## Connections

Follows from: `scene.death-house-attic`

Leads to: `scene.meeting-father-donavich`, `scene.meeting-ireena-and-ismark`

Objects involved: `object.curse-boundary` (the boundary between the house and the outside world is the central challenge of this scene)

Rules in effect: `rule.eternal-curse` (the house obeys the same dark logic as all of Barovia), `rule.mists-imprisonment` (the mist prevents any exit other than through the house's own ritual)
