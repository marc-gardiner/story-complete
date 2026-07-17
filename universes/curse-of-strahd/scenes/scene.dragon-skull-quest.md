```json
{
  "id": "scene.dragon-skull-quest",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "primary_character": "character.adventuring-party",
  "location": "location.castle-ravenloft",
  "object": "object.dragon-skull",
  "scene_type": "standard",
  "prominence": "major",
  "pass_threshold": 0.85,
  "preconditions": [
    "The party has been inside Castle Ravenloft and is aware of Argynvost's skull",
    "The party has met Vladimir Horngaard and understands the need to return the skull"
  ],
  "world_change": [
    {
      "id": "dragon-skull-recovered",
      "description": "Argynvost's skull has been retrieved from Castle Ravenloft and can be returned to Argynvostholt"
    }
  ],
  "secondary_characters": [],
  "character_state": {
    "emotional": "focused",
    "expectation": "The skull is a trophy \u2014 Strahd keeps it displayed somewhere prominent; finding it means navigating the castle with a specific object in mind",
    "fear": "That the skull's location is guarded specifically, or that retrieving it will require a confrontation they are not yet equipped for"
  },
  "character_state_after": {
    "emotional": "triumphant",
    "shift": "Taking the skull is a small act of defiance against Strahd's display of conquest \u2014 the party has reclaimed something he took, and they feel the weight of that symbolism even if they cannot name it"
  },
  "expected_outcomes": [
    {
      "id": "scene.dragon-skull-quest/o1",
      "outcome": "The party has the skull in their possession and is leaving Castle Ravenloft with it; condition.dragon-skull-restored is achievable"
    },
    {
      "id": "scene.dragon-skull-quest/o2",
      "outcome": "The party knows where the skull goes and what lighting the beacon will accomplish"
    },
    {
      "id": "scene.dragon-skull-quest/o3",
      "outcome": "If the party drew significant attention during the retrieval, Strahd's servants will be alert to their presence in the castle going forward; the element of surprise in future visits is diminished"
    }
  ],
  "connections": {
    "follows_from": [
      "scene.meeting-vladimir-horngaard",
      "scene.entering-castle-ravenloft"
    ],
    "leads_to": [
      "scene.navigating-the-castle"
    ],
    "contrasts_with": [],
    "rules_in_effect": [
      "rule.strahd-dominion",
      "rule.servants-of-strahd",
      "rule.darkness-eternal"
    ]
  },
  "tags": [
    "curse-of-strahd",
    "castle-ravenloft",
    "dragon-skull",
    "argynvost",
    "order-of-silver-dragon",
    "heist"
  ]
}
```

# Scene: Recovering Argynvost's Skull

## Setup

Castle Ravenloft keeps its trophies. Strahd has occupied these halls for centuries, and the things he has taken from his enemies are displayed with the care of a man who understands that conquest is not complete until it is witnessed. The skull of Argynvost — a silver dragon, slain when the Order of the Silver Dragon made its last stand against Strahd — sits in a place of prominence. It is enormous, the skull of a creature thirty feet from nose to tail, cleaned to white and set on a stone plinth like an altarpiece.

The party came to Ravenloft for other reasons. They find the skull while navigating the castle's interior.

## The Interaction

The hall where the skull rests is long and cold and intended to impress. The skull faces the entrance, and the effect is exactly what Strahd intended: something this large, this empty, that was once alive and powerful and is now a decoration — the message is clear without words.

The skull can be moved. It is heavy but not impossibly so for a party working together. The challenge is not the weight but the castle: taking an object this size through the corridors of Ravenloft requires either a clear path or the willingness to fight for one. The castle is not empty, and the servants of Strahd who patrol it will not ignore a party carrying a dragon skull toward the exit.

The party may choose to split — some carrying the skull, some providing cover — or to find a route through the castle that avoids the main patrols. There are passages in Ravenloft that are not commonly used, ways through that a careful searcher can identify.

Strahd himself may be aware that the skull is being taken. Whether he acts on that awareness depends on his mood and whether the party has more pressing problems to keep him occupied. He may allow the theft — he is curious about the party, and curious creatures sometimes let things happen to see what the consequences are.

## Expected Outcomes

- **Severity: blocking** — The party has the skull in their possession and is leaving Castle Ravenloft with it; condition.dragon-skull-restored is achievable
- **Severity: blocking** — The party knows where the skull goes and what lighting the beacon will accomplish
- **Severity: warning** — If the party drew significant attention during the retrieval, Strahd's servants will be alert to their presence in the castle going forward; the element of surprise in future visits is diminished

## When It Goes Wrong

If the party is caught moving the skull by a significant patrol, the fight happens with the skull as an obstacle — it cannot be abandoned without losing everything they came for, and fighting while protecting a large, fragile object is complicated. The skull will survive minor damage, but if the party is routed, they may have to leave it and return.

If Strahd personally intervenes to stop the theft, the party is in the most dangerous possible situation — facing Strahd while encumbered, in his own castle, without the artifacts assembled. Retreat is the only viable option.

## World Change

Argynvost's skull is out of the castle. The trophy is no longer Strahd's to display. The skull is now the party's to deliver, and delivering it to Argynvostholt will activate the beacon and release the Order's knights from their centuries-long vigil. The party has subtracted something from Strahd's collection and added it to the column of things that can be put right.

## Connections

Follows from: `scene.meeting-vladimir-horngaard`, `scene.entering-castle-ravenloft`

Leads to: `scene.navigating-the-castle`

Objects involved: `object.castle-domain` (the skull is a feature of the castle's interior geography and Strahd's curation of his conquests)

Rules in effect: `rule.strahd-dominion` (taking from Strahd's castle is taking from Strahd's domain — it is an act with weight), `rule.servants-of-strahd`, `rule.darkness-eternal`
