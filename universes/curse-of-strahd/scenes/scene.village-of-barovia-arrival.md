```json
{
  "id": "scene.village-of-barovia-arrival",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "primary_character": "character.adventuring-party",
  "location": "location.village-of-barovia",
  "object": "object.village-settlement",
  "scene_type": "standard",
  "prominence": "major",
  "pass_threshold": 1.0,
  "preconditions": [
    {
      "source": "scene.entering-svalich-woods",
      "outcome": "barovia-entered"
    }
  ],
  "world_change": [
    {
      "id": "village-reached",
      "description": "The party has emerged from the Svalich Woods and arrived at the Village of Barovia"
    },
    {
      "id": "fear-landscape-learned",
      "description": "The party has seen that the people of Barovia live in constant fear and oppression"
    }
  ],
  "tags": [
    "curse-of-strahd",
    "arrival",
    "settlement"
  ],
  "expected_outcomes": [
    {
      "id": "scene.village-of-barovia-arrival/o1",
      "outcome": "The party understands they are in a land where hope is scarce and darkness is dominant"
    },
    {
      "id": "scene.village-of-barovia-arrival/o2",
      "outcome": "The party learns that Strahd is the power here and that escape is not possible through ordinary means"
    },
    {
      "id": "scene.village-of-barovia-arrival/o3",
      "outcome": "The party discovers that the normal rules of reality have changed—the sun does not work right, the dead do not stay buried, the boundaries between life and death are thin"
    }
  ],
  "connections": {
    "follows_from": [
      "scene.entering-svalich-woods"
    ],
    "leads_to": [
      "scene.meeting-ireena-and-ismark"
    ],
    "rules_in_effect": [
      "rule.eternal-curse",
      "rule.darkness-eternal",
      "rule.servants-of-strahd"
    ]
  },
  "character_state": {
    "emotional": "anxious",
    "expectation": "The party hopes to find information, safety, or at least an explanation for the strangeness they have walked through",
    "fear": "That the people of this place cannot or will not help them, and that there is no ordinary way home"
  },
  "character_state_after": {
    "emotional": "dismayed",
    "shift": "The party has seen oppression written into the faces of people who have forgotten what hope looks like — the danger is no longer abstract, it lives in every shuttered window and averted gaze"
  }
}
```

# Scene: Village of Barovia Arrival

## Setup

The party emerges from the Svalich Woods—whether they understand how much time has passed is unclear. The fog parts, revealing a small village built of old stone and weathered wood. The buildings cluster tightly for protection. The streets are narrow. Everything smells of damp earth and decay. It is midday, yet the sky is gray and the sunlight (if it can be called that) is thin and sickly. A few villagers move hurriedly about their business, avoiding eye contact with the strangers. A church stands prominently. A tavern (The Blood of the Vine) beckons with the promise of warmth. The parish graveyard is alarmingly well-tended—too well-tended, given how poor the village appears.

## The Interaction

The villagers are wary but not immediately hostile. They have seen adventurers before. They know what adventurers become in Barovia: dead, or worse. When the party asks questions—Where is this? How do we leave? What happened to the sun?—the villagers give short, evasive answers that hint at horrors without naming them. Strahd. The curse. The fog. The graveyard. No one leaves Barovia. No one can.

A few villagers may approach quietly, desperate to ask for help rescuing someone taken by Strahd or stopped by servants. Most simply avoid the party, not wanting to be seen talking to them and thus marked as conspirators.

## Expected Outcomes

- **Severity: blocking** — The party understands they are in a land where hope is scarce and darkness is dominant
- **Severity: blocking** — The party learns that Strahd is the power here and that escape is not possible through ordinary means
- **Severity: warning** — The party discovers that the normal rules of reality have changed—the sun does not work right, the dead do not stay buried, the boundaries between life and death are thin

## When It Goes Wrong

If the party tries to force information out of the villagers or acts with excessive aggression, the villagers will flee into their homes and lock the doors. The village becomes a dead place—no information available, no supplies obtainable, just closed doors and curtained windows. The party feels the weight of the village's despair pressing down on them.

If the party desecrates the graveyard or offends the church, the graveyard's dead may rise. Not immediately—wait until night for that.

## World Change

The party has witnessed the oppression that Strahd imposes. They understand now that this is not a normal land—the rules are different, the danger is constant, and the people are broken by centuries of fear. The party has also learned of places and things: the tavern, the church, the graveyard, the general direction toward Vallaki.

The party has entered a world shaped by Strahd's will. Every sight, every interaction, every sense of dread is proof of his power.

## Connections

Follows from: `scene.entering-svalich-woods`

Leads to: `scene.meeting-ireena-and-ismark` (NPCs approach the party, seeking aid)

Rules in effect: `rule.eternal-curse`, `rule.darkness-eternal`, `rule.servants-of-strahd`
