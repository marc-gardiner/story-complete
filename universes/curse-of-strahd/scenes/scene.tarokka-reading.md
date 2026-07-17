```json
{
  "id": "scene.tarokka-reading",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "primary_character": "character.adventuring-party",
  "location": "location.barovia-realm",
  "object": "object.tarokka-deck",
  "scene_type": "standard",
  "prominence": "major",
  "pass_threshold": 1.0,
  "preconditions": [
    {
      "source": "scene.finding-madam-eva",
      "outcome": "tarokka-reading-offered"
    }
  ],
  "world_change": [
    {
      "id": "holy-symbol-location-known",
      "description": "The Tarokka reading has revealed the location where the holy symbol of Ravenloft rests"
    },
    {
      "id": "sunsword-location-known",
      "description": "The Tarokka reading has revealed the location where the legendary Sunsword is hidden"
    },
    {
      "id": "tome-location-known",
      "description": "The Tarokka reading has revealed the location where the Tome of Strahd is sealed away"
    },
    {
      "id": "key-ally-identified",
      "description": "The Tarokka reading has named the fated ally who will aid the party against Strahd"
    }
  ],
  "tags": [
    "curse-of-strahd",
    "tarokka",
    "world-state-setter"
  ],
  "expected_outcomes": [
    {
      "id": "scene.tarokka-reading/o1",
      "outcome": "The party has received the Tarokka reading and knows where the three artifacts are and who the ally is"
    },
    {
      "id": "scene.tarokka-reading/o2",
      "outcome": "The party understands that these locations are fixed facts in the world—not prophecy, but revelation of what already is"
    },
    {
      "id": "scene.tarokka-reading/o3",
      "outcome": "The party begins to grasp that they are not agents of free will in Barovia, but actors in a play whose scenes are already written by fate"
    }
  ],
  "connections": {
    "follows_from": [
      "scene.finding-madam-eva"
    ],
    "leads_to": [
      "scene.interpreting-the-reading"
    ],
    "rules_in_effect": []
  },
  "secondary_characters": [
    "character.madam-eva"
  ],
  "character_state": {
    "emotional": "nervous",
    "expectation": "The party hopes the cards will give them something actionable — a map, a name, a plan",
    "fear": "That what the cards reveal will demand more than they are capable of giving"
  },
  "character_state_after": {
    "emotional": "stunned",
    "shift": "The reading has handed them a mission that is both entirely clear and enormously daunting — they now know exactly what must be done and exactly how far they are from being able to do it"
  }
}
```

# Scene: The Tarokka Reading

## Setup

Madam Eva sits before the party. Between her hands is an ancient deck of cards—the Tarokka. The cards are worn but beautiful, depicting strange symbols and figures. She shuffles them with ritualistic precision. The air in the tent (or around the wagon) grows still. The outside world seems to fade away. Madam Eva speaks in a voice that sounds older than time: "I shall read for you. The cards speak what is and what must be. Listen well."

## The Interaction

Madam Eva draws four cards, laying them in a specific pattern. Each card is a revelation:

1. **The First Card** — Where does aid come from? This card names the NPC who is fated to be the party's greatest ally. It may be Van Richten, or Ezmerelda, or another figure the party has not yet met. Madam Eva interprets: "You will not walk this road alone. {{card_ally}} comes to aid you."

2. **The Second Card** — Where lies the weapon to pierce the dark? This card reveals the location of the Sunsword. Madam Eva interprets: "The legendary blade rests {{sunsword_location}}. It is the weapon your enemy fears."

3. **The Third Card** — What is the source of knowledge? This card reveals where the Tome of Strahd is hidden. Madam Eva interprets: "His journal lies {{tome_location}}. Know your enemy, and you are halfway to victory."

4. **The Fourth Card** — What is the key to faith? This card reveals where the holy symbol rests. Madam Eva interprets: "The symbol of the faith rests {{holy_symbol_location}}. With it, the darkness may be turned back."

## Expected Outcomes

- **Severity: blocking** — The party has received the Tarokka reading and knows where the three artifacts are and who the ally is
- **Severity: blocking** — The party understands that these locations are fixed facts in the world—not prophecy, but revelation of what already is
- **Severity: warning** — The party begins to grasp that they are not agents of free will in Barovia, but actors in a play whose scenes are already written by fate

## When It Goes Wrong

If the party questions whether the reading is true or attempts to negotiate the results, Madam Eva will fix them with a stare that suggests they have just insulted the structure of reality itself. The cards do not lie. Fate does not negotiate.

If the party attempts to reject the reading or to choose a different path, they may find that Madam Eva's interpretation haunts them—that the places and people named by the cards keep appearing in their path regardless, as though fate is insisting on being fulfilled.

## World Change

The party now possesses information that transforms them from refugees into questers. They have a mission: find the artifacts and the ally, then confront Strahd. The world-state has been set by the reading. The three artifact locations are now fixed facts. The ally's identity is now known. These outcomes are so significant that they unlock subsequent stories and scenes.

The reading produces the four condition IDs as typed preconditions:
- `condition.holy-symbol-location-known`
- `condition.sunsword-location-known`
- `condition.tome-location-known`
- `condition.key-ally-identified`

## Connections

Follows from: `scene.finding-madam-eva`

Leads to: `scene.interpreting-the-reading` (the party must process what they have learned)

Objects involved: `object.tarokka-deck` (the instrument of revelation)
