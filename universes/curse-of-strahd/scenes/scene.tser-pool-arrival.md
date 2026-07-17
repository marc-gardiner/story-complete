```json
{
  "id": "scene.tser-pool-arrival",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "primary_character": "character.adventuring-party",
  "location": "location.tser-pool-encampment",
  "object": "object.vistani-hospitality",
  "scene_type": "threshold",
  "prominence": "major",
  "pass_threshold": 0.85,
  "preconditions": [
    "The party has entered Barovia through the Svalich Woods"
  ],
  "world_change": [
    {
      "id": "vistani-hospitality-received",
      "description": "The party is welcomed at Tser Pool, fed and sheltered, and has access to Madam Eva for the Tarokka reading"
    }
  ],
  "secondary_characters": [
    "character.madam-eva"
  ],
  "character_state": {
    "emotional": "cautious",
    "expectation": "The party hopes the Vistani camp will offer food, rest, and perhaps information \u2014 things that have been scarce since entering Barovia",
    "fear": "That the Vistani's famous freedom of movement through Barovia comes at a cost the party does not yet understand"
  },
  "character_state_after": {
    "emotional": "cautiously-hopeful",
    "shift": "The warmth of the camp and the quality of the welcome have lowered the party's guard \u2014 which is exactly what was intended, and which may be exactly right"
  },
  "expected_outcomes": [
    {
      "id": "scene.tser-pool-arrival/o1",
      "outcome": "The party arrives at Tser Pool and receives Vistani hospitality"
    },
    {
      "id": "scene.tser-pool-arrival/o2",
      "outcome": "The party meets Madam Eva and understands that the Tarokka reading is available to them"
    },
    {
      "id": "scene.tser-pool-arrival/o3",
      "outcome": "The party notices that the Vistani's freedom of movement in Barovia \u2014 their apparent immunity to the oppression that weighs on the Barovians \u2014 is itself a kind of arrangement with the land's power, the details of which are not fully explained"
    }
  ],
  "connections": {
    "follows_from": [
      "scene.entering-svalich-woods"
    ],
    "leads_to": [
      "scene.finding-madam-eva"
    ],
    "contrasts_with": [],
    "rules_in_effect": [
      "rule.tarokka-fate-binding"
    ]
  },
  "tags": [
    "curse-of-strahd",
    "vistani",
    "tser-pool",
    "threshold",
    "hospitality"
  ]
}
```

# Scene: Arrival at Tser Pool

## Setup

The road through the Svalich Woods is not hospitable. It is dark in ways that have nothing to do with the time of day. The trees lean. The sounds are wrong. So when the firelight becomes visible through the trees — warm, orange, entirely unlike the grey and cold that has characterized everything since the party entered Barovia — the reaction is immediate and physical. The smell of cooking reaches them before the camp does.

Tser Pool encampment is built around a clearing beside a dark lake. Wagons painted in faded colors are arranged in a loose circle. Children run between them. A large fire at the center has a pot suspended above it. The people here move with an ease and comfort that seems almost offensive given what the party has seen of Barovia so far. They look like people who are not afraid, which in this land is the strangest thing the party has yet encountered.

## The Interaction

The Vistani see the party before the party sees all of them. By the time the party reaches the edge of the clearing, someone is already moving to greet them — not cautiously, but with the expansive welcome of people who have something to offer and know it.

They are brought to the fire. Food is pressed on them without negotiation. Wine follows. The quality of both is significantly better than anything available in the village of Barovia. The Vistani who host them are curious about the newcomers, ask questions, and tell stories — some of which contain information about Barovia that the party would struggle to get anywhere else, delivered as entertainment rather than intelligence briefing.

At some point in the evening, a silence falls. The Vistani who have been managing the party's welcome step back almost imperceptibly. From one of the larger wagons, Madam Eva emerges. She moves through the camp with the deliberate calm of someone who has never in her life been uncertain about where she was going or why. She sits down near the fire — not exactly across from the party, but positioned so that she can see them clearly — and looks at each of them in turn with the thoroughness of an assessment.

She says she has been expecting them. She says she knows what they need. She says she will read the cards for them when they are ready. There is no pressure. She says this with the tone of someone announcing a fact about the weather.

## Expected Outcomes

- **Severity: blocking** — The party arrives at Tser Pool and receives Vistani hospitality
- **Severity: blocking** — The party meets Madam Eva and understands that the Tarokka reading is available to them
- **Severity: warning** — The party notices that the Vistani's freedom of movement in Barovia — their apparent immunity to the oppression that weighs on the Barovians — is itself a kind of arrangement with the land's power, the details of which are not fully explained

## When It Goes Wrong

If the party is hostile to or suspicious of the Vistani welcome — which is a reasonable response given everything they have encountered — the Vistani will not withdraw the hospitality, but the warmth will become more formal. The food is still offered. The fire is still shared. But the stories stop, and Madam Eva does not emerge that evening. The party must seek her out the following morning, and she will read for them — but the context will be less generous.

If a party member steals from the camp or behaves with deliberate disrespect, the hospitality ends and the party is asked to leave. Madam Eva's reading can be obtained later, but it will cost something beyond time.

## World Change

The party now has access to Madam Eva and the Tarokka reading. More importantly, they have been reminded that warmth and human connection exist in Barovia — the Vistani carry it with them. This matters for morale and for understanding the land: the darkness is not total. The things worth protecting are still present.

## Connections

Follows from: `scene.entering-svalich-woods`

Leads to: `scene.finding-madam-eva` (the party seeks out Madam Eva for the reading)

Objects involved: `object.vistani-hospitality` (the specific quality of welcome the Vistani offer, which is unlike anything else in Barovia)

Rules in effect: `rule.tarokka-fate-binding` (the reading Madam Eva is about to offer is not optional — fate has arranged this meeting)
