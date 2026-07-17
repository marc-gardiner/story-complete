```json
{
  "id": "scene.meeting-the-abbot",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "primary_character": "character.adventuring-party",
  "location": "location.abbey-of-saint-markovia",
  "object": "object.abbey-sanctuary",
  "scene_type": "standard",
  "prominence": "major",
  "pass_threshold": 0.85,
  "preconditions": [
    {
      "source": "scene.krezk-arrival",
      "outcome": "krezk-entered"
    }
  ],
  "world_change": [
    {
      "id": "abbot-met",
      "description": "The party understands the Abbey's purpose and The Abbot's bargain — he will grant boons if they help him complete the bride for Strahd"
    }
  ],
  "secondary_characters": [
    "character.the-abbot",
    "character.cyrus-belview"
  ],
  "character_state": {
    "emotional": "cautious",
    "expectation": "The party expects a holy man in a holy place — sanctuary, guidance, perhaps healing",
    "fear": "That the Abbey is another trap; that safety in Barovia is always a surface concealing something worse"
  },
  "character_state_after": {
    "emotional": "unsettled",
    "shift": "The Abbot's power and certainty are undeniable, but his plan is monstrous — the party must decide what they believe about ends justifying means, and whether helping him is collaboration or strategy"
  },
  "expected_outcomes": [
    {
      "id": "scene.meeting-the-abbot/o1",
      "outcome": "The party understands The Abbot's purpose and the nature of his bargain"
    },
    {
      "id": "scene.meeting-the-abbot/o2",
      "outcome": "The party has met Cyrus Belview and understands that the mongrelfolk of the Abbey are The Abbot's creation — people he has modified in pursuit of an earlier, abandoned project"
    },
    {
      "id": "scene.meeting-the-abbot/o3",
      "outcome": "If the party challenges The Abbot's plan directly, he does not argue; he simply looks at them with patient incomprehension, as though they have failed to grasp something obvious — his certainty is more disturbing than any threat would be"
    }
  ],
  "connections": {
    "follows_from": [
      "scene.krezk-arrival"
    ],
    "leads_to": [
      "scene.vasilka-revealed"
    ],
    "contrasts_with": [],
    "rules_in_effect": [
      "rule.dark-powers-corruption",
      "rule.eternal-curse"
    ]
  },
  "tags": ["curse-of-strahd", "krezk", "abbey", "the-abbot", "social", "moral-choice"]
}
```

# Scene: Meeting The Abbot

## Setup

The Abbey of Saint Markovia sits atop the hill above Krezk like a crown that no longer fits the head wearing it. Its walls are old and thick. Its courtyard contains things that shuffle and moan — shapes in the shadows that are almost human but wrong in ways the eye does not immediately parse. The main doors open before the party knocks. The Abbot is already there, waiting, as though he knew they were coming. He probably did.

## The Interaction

The Abbot is beautiful in an unsettling way — a perfection that reads as too complete, too unmarked by time or sorrow. He wears humble robes but moves with the ease of something that has never been threatened. His smile is warm and his voice is resonant, and neither quality manages to make the party comfortable.

He welcomes them. He offers healing. He speaks of Barovia with compassion and of Strahd with something that might be pity. He explains his project with the serene confidence of a being who has decided a thing is right and has never once reconsidered.

The plan is this: Strahd's curse on Barovia is sustained by his obsession. His obsession is rooted in loss — in Tatyana, the woman he loved and could never keep. If Strahd could be satisfied — truly, completely satisfied — the obsession might lift. The curse might lift. The land might breathe. Therefore, The Abbot is building Strahd a bride. A perfect woman, assembled from parts. He calls her Vasilka. When she is complete, he will present her to Strahd as a gift.

He says this the way a physician explains a necessary surgery. The logic has an internal consistency that is difficult to immediately refute. He is a celestial — a deva — fallen from grace through centuries of proximity to Barovia's darkness. He no longer registers that his compassion has curdled into something that treats people as components.

He needs one thing: a proper wedding dress. Strahd's bride must be presented properly. He asks the party to find one — and in exchange, he will offer his considerable healing gifts, his knowledge of the land, and his blessing for whatever confrontation awaits them.

Cyrus Belview, a mongrelfolk servant, lurks at the edges of the conversation — eager, anxious, loyal to The Abbot in the way of someone who has no other source of identity.

## Expected Outcomes

- **Severity: blocking** — The party understands The Abbot's purpose and the nature of his bargain
- **Severity: blocking** — The party has met Cyrus Belview and understands that the mongrelfolk of the Abbey are The Abbot's creation — people he has modified in pursuit of an earlier, abandoned project
- **Severity: warning** — If the party challenges The Abbot's plan directly, he does not argue; he simply looks at them with patient incomprehension, as though they have failed to grasp something obvious — his certainty is more disturbing than any threat would be

## When It Goes Wrong

If the party attacks The Abbot, they discover they are hopelessly outmatched. He does not become angry. He restrains them with minimal effort and then expresses something like disappointment. He will not kill them — they may yet be useful — but they will be escorted out and the Abbey will be closed to them until they demonstrate better judgment.

If a party member accepts healing from The Abbot without understanding his nature, they may later feel uncomfortable with the source of that restoration. The healing is real. The moral texture of accepting it is not clean.

## World Change

The party now has a named contact at the Abbey who can provide healing and information. They also have a moral weight to carry: The Abbot's plan is not obviously wrong by his own logic, and he is more powerful than anyone they have met outside of Strahd himself. Engaging with him — or deciding not to — is a choice that will follow them through Krezk.

## Connections

Follows from: `scene.krezk-arrival`

Leads to: `scene.vasilka-revealed` (the full horror of the project becomes clear when they see it)

Objects involved: `object.refuge-sought` (the Abbey was supposed to be sanctuary; it is something more complicated)

Rules in effect: `rule.dark-powers-corruption` (The Abbot is the proof that proximity to Barovia's darkness deforms even celestial beings), `rule.eternal-curse`
