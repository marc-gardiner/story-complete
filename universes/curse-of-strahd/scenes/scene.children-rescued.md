```json
{
  "id": "scene.children-rescued",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "primary_character": "character.adventuring-party",
  "location": "location.werewolf-den",
  "object": "object.silver-weapons",
  "scene_type": ["resolution", "happy-path"],
  "prominence": "major",
  "pass_threshold": 0.8,
  "preconditions": [
    {
      "source": "scene.werewolf-den-infiltration",
      "outcome": "werewolf-den-resolved"
    }
  ],
  "world_change": [
    {
      "id": "captive-children-freed",
      "description": "The children held in the Shrine of Mother Night (area Z7) have been removed from the den — traumatized but alive",
      "outcome_type": "signal"
    },
    {
      "id": "kiril-threat-resolved",
      "description": "Kiril Stoyanovich is dead, driven off, or still alive but the pack is too disrupted to pursue — the immediate lycanthropy threat to Barovia's roads is reduced",
      "outcome_type": "state-change"
    },
    {
      "id": "zuleika-debt-honored",
      "description": "Zuleika Toranescu's cooperation — she wanted Kiril dead in exchange for Emil's release — has produced an outcome; her position within the pack is changed",
      "outcome_type": "state-change"
    }
  ],
  "tags": [
    "curse-of-strahd",
    "wilderness",
    "werewolves",
    "rescue"
  ],
  "expected_outcomes": [
    {
      "id": "scene.children-rescued/o1",
      "outcome": "Children are extracted from the den alive"
    },
    {
      "id": "scene.children-rescued/o2",
      "outcome": "Kiril is dead, incapacitated, or the party outpaced him"
    },
    {
      "id": "scene.children-rescued/o3",
      "outcome": "Zuleika's cooperation is acknowledged — Emil's freedom is either honored or deferred"
    },
    {
      "id": "scene.children-rescued/o4",
      "outcome": "A wereraven accompanies the children to Krezk"
    }
  ],
  "connections": {
    "follows_from": [
      "scene.werewolf-den-infiltration"
    ],
    "contrasts_with": [],
    "rules_in_effect": []
  },
  "secondary_characters": [
    "character.kiril-stoyanovich"
  ],
  "character_state": {
    "emotional": "urgent",
    "expectation": "The children are in wooden cages in the shrine — the party knows where they are and must get them out before Kiril's return triggers the Die Kinder event, in which he hunts the children himself if they flee while he lives",
    "fear": "That Kiril returns before the children are safely away; that the traumatized children will not cooperate with calm; that the party cannot fight the full pack and carry children at the same time"
  },
  "character_state_after": {
    "emotional": "exhausted",
    "shift": "The children are out. They are not okay — they have been in cages in a cave full of werewolves — but they are breathing, and they are moving, and the wereraven observer from Krezk is already there to guide them west toward the village. The pack behind the party is either silent because Kiril is dead, or temporarily leaderless. Either way, the mountain cave recedes. The road down feels longer than the road up."
  }
}
```

# Scene: The Children Rescued

The captive children are held in the Shrine of Mother Night (area Z7) in wooden cages — traumatized, quiet, and watching the party with the wariness of children who have learned that adult attention is not reliably safe. Zuleika Toranescu guards them. She is Emil's wife, she despises Kiril, and she has been cooperating with the party on the understanding that her husband will be freed and Kiril will be dealt with.

Getting the children out requires timing. If Kiril is still alive, he will hunt them himself the moment he learns they are fleeing — this is the "Die Kinder" scenario, and it is brutal. The party must either kill Kiril before extracting the children, or move fast enough that the pack is too disrupted to coordinate pursuit.

The children are traumatized. They need calm before they will move. A calm emotions spell works; so does a persuasive voice and a credible reason to trust this particular group of adults. Once moving, a wereraven from Krezk can guide them west to the village — the connection between the Keepers of the Feather and Krezk makes this possible.

## Setup

- The children are in area Z7 in wooden cages; Zuleika is present
- Kiril is either dead (if the party killed him during infiltration), driven off, or will return
- The exit route leads back through the den's entrance cave and down toward Lake Zarovich

## Expected Outcomes

- Children are extracted from the den alive
- Kiril is dead, incapacitated, or the party outpaced him
- Zuleika's cooperation is acknowledged — Emil's freedom is either honored or deferred
- A wereraven accompanies the children to Krezk

## When It Goes Wrong

- Kiril returns while the party is still in the den with the children — Die Kinder triggers, and the pack hunts
- The children panic and scatter in the cave system — the party must find them again under pressure
- Zuleika turns on the party if they fail to deal with Kiril; her loyalty was always conditional
