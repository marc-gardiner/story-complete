```json
{
  "id": "scene.baba-lysaga-confrontation",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "primary_character": "character.adventuring-party",
  "location": "location.ruins-of-berez",
  "object": "object.winery-gems",
  "scene_type": ["resolution", "happy-path"],
  "prominence": "major",
  "pass_threshold": 0.85,
  "preconditions": [
    {
      "source": "scene.ruins-of-berez-approach",
      "outcome": "berez-entered"
    }
  ],
  "world_change": [
    {
      "id": "baba-lysaga-resolved",
      "description": "Baba Lysaga is defeated or driven off; the winery gem she held can be recovered"
    }
  ],
  "secondary_characters": [
    "character.baba-lysaga"
  ],
  "character_state": {
    "emotional": "grim",
    "expectation": "A hard fight against something ancient and malevolent; victory possible but not guaranteed",
    "fear": "That Baba Lysaga is not just powerful but genuinely beyond what they can manage — that Barovia has handed them an enemy they cannot defeat"
  },
  "character_state_after": {
    "emotional": "drained",
    "shift": "Baba Lysaga is not a villain with a plan; she is grief calcified into mania over centuries, and beating her feels less like triumph than like surviving a natural disaster"
  },
  "expected_outcomes": [
    {
      "id": "scene.baba-lysaga-confrontation/o1",
      "outcome": "Baba Lysaga is defeated, driven off, or otherwise neutralized; the party can access the winery gem she held"
    },
    {
      "id": "scene.baba-lysaga-confrontation/o2",
      "outcome": "The party has the gem in hand and can leave the ruins of Berez"
    },
    {
      "id": "scene.baba-lysaga-confrontation/o3",
      "outcome": "If the party destroyed the hut or drove Baba Lysaga into the water, she has not been permanently destroyed — she will reform, eventually, and she will remember"
    }
  ],
  "connections": {
    "follows_from": [
      "scene.ruins-of-berez-approach"
    ],
    "leads_to": [
      "scene.winery-cleared"
    ],
    "contrasts_with": [],
    "rules_in_effect": [
      "rule.servants-of-strahd",
      "rule.darkness-eternal",
      "rule.dark-powers-corruption"
    ]
  },
  "tags": ["curse-of-strahd", "berez", "baba-lysaga", "resolution", "combat", "winery-gems"]
}
```

# Scene: Confronting Baba Lysaga

## Setup

Baba Lysaga's hut sits on a mound of earth above the flood line, and up close it is clear that the mound is not natural — it is made of compacted debris, old timber, bones, and things that have sunk in from the water over decades. The door is open. The lights inside are not fire; they are something colder, greenish, and they illuminate a space that is more cave than room — every surface covered, stacked, hung with fetishes and jars and things that once were alive.

She is inside. She is very old. She is not surprised.

## The Interaction

Baba Lysaga is ancient in the way of a tree that has survived every storm by becoming harder than the storms. She was Strahd's nursemaid when he was a mortal child, and the years between then and now have not been kind to her interior life. She believes, with the total conviction of the truly mad, that she is Strahd's mother. Not metaphorically. She experienced the centuries after his transformation as the continuation of a relationship, and Barovia's darkness sustained that delusion past all breaking.

She speaks to the party as trespassers in her home and intruders in her son's land. She is not posturing — she genuinely does not understand why they are here if not to threaten what she loves. She will try to kill them without hesitation once it is clear they intend to take the gem.

The gem is real and it is here — one of the three stolen from the Wizard of Wines, the source of the winery's ability to produce its blessed vintages. Baba Lysaga uses it as a power focus. It sits in a place of prominence in the hut, nested in fetish materials, incorporated into whatever ritual she performs in the dark watches of the night.

Taking it without a fight is not possible. She does not reason about it because she does not reason about any claim of the party's. But she can be driven off — she is ancient but not limitless, and the hut is not invulnerable. A sufficiently powerful assault will force her to retreat, buying the party time to take the gem before she reconstitutes her position.

The fight happens in a space that is difficult for large parties — the hut is cramped, the area around it is muddy and unstable, and the animated hut itself may move during the confrontation if she chooses.

## Expected Outcomes

- **Severity: blocking** — Baba Lysaga is defeated, driven off, or otherwise neutralized; the party can access the winery gem she held
- **Severity: blocking** — The party has the gem in hand and can leave the ruins of Berez
- **Severity: warning** — If the party destroyed the hut or drove Baba Lysaga into the water, she has not been permanently destroyed — she will reform, eventually, and she will remember

## When It Goes Wrong

If the party is unprepared for the animated hut to become a combatant, they may find themselves fighting both the structure and its inhabitant simultaneously — a genuinely dangerous situation. The hut acts on Baba Lysaga's turn and obeys her without command.

If the party attempts to reason with her about the gem, she will speak at length about her son and his needs and the intruders who do not understand what they are asking for. The conversation is not productive, but it is illuminating — the depth of her delusion is a kind of tragedy, and the party will have to decide whether that matters.

## World Change

Baba Lysaga is no longer an obstacle to the winery gem she held. The ruins of Berez are as safe as they are going to get. The gem is in the party's possession. This is one of three required to fully restore the winery, and the party has taken a significant step toward that condition.

## Connections

Follows from: `scene.ruins-of-berez-approach`

Leads to: `scene.winery-cleared`

Objects involved: `object.winery-gems` (the specific gem Baba Lysaga held and the reason the party came here)

Rules in effect: `rule.servants-of-strahd` (Baba Lysaga is the most devoted servant Strahd has — older than his vampirism, more constant than any undead loyalty), `rule.darkness-eternal`, `rule.dark-powers-corruption`
