```json
{
  "id": "story.village-of-barovia-darkness",
  "type": "story",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "tags": ["curse-of-strahd", "village-of-barovia", "faith"],
  "story_type": "core-journey",
  "character": "character.adventuring-party",
  "scenes": [
    "scene.meeting-father-donavich",
    "scene.doru-confrontation",
    "scene.doru-fate-resolved",
    "scene.tser-pool-arrival"
  ],
  "entry_conditions": [
    { "condition": "The party is in the village of Barovia and aware of the Vistani camp" }
  ],
  "world_effects": [
    "The party understands the cost that adventurers before them have already paid",
    "Father Donavich's arc is advanced — Doru's fate resolved",
    "The party has reached Tser Pool and Madam Eva"
  ],
  "connections": {
    "follows_from": ["story.arrival-in-barovia"],
    "leads_to": ["story.tarokka-reading"],
    "contrasts_with": [],
    "foreshadows": ["story.gather-the-allies"]
  },
  "emotional_arc": [
    { "scene": "scene.meeting-father-donavich", "beat": "The party encounters faith that has been broken without being abandoned — Father Donavich still prays but no longer believes anyone is listening, and the party must decide whether to treat that as weakness or as the most honest thing they have seen in Barovia" },
    { "scene": "scene.doru-confrontation", "beat": "Doru is the last adventurer who came here to do what this party came to do, and he failed so completely that his own father locks him in the church basement — the party confronts what they might become" },
    { "scene": "scene.tser-pool-arrival", "beat": "The Vistani camp is warm, fed, and alive in a way nothing else in Barovia has been — the relief of this is immediately complicated by the question of what accommodation they have made with Strahd to survive here" }
  ]
}
```

# Story: Village of Barovia — Darkness Below

The party lingers in the village long enough to hear Father Donavich's prayer and learn what happened to the last person who came to Barovia to fight. Doru, the priest's son, led a mob to Castle Ravenloft and came home a vampire spawn. His father has kept him imprisoned in the church basement ever since, refusing to end what his son has become. When the party descends to meet Doru, they are looking at the direct consequence of the same optimism that brought them here. The road to Tser Pool and Madam Eva waits — but the village makes sure they do not leave naive.

## Scenes

1. `scene.meeting-father-donavich` — The party meets the grief-worn priest and learns the cost of the last uprising against Strahd
2. `scene.doru-confrontation` — The party faces Doru in the church basement — Strahd's lesson, delivered in miniature
3. `scene.tser-pool-arrival` — The party reaches the Vistani encampment and first sees what it looks like to live in Barovia rather than fight it

## What This Story Is About

Precedent and warning. Every adventurer who comes to Barovia intending to free it is following in someone else's footsteps — and those footsteps end badly. Doru's fate is not punishment for cowardice; he was brave. He led twenty people to the castle. Strahd made an example of him because examples are the most efficient form of discouragement. Father Donavich's broken faith is the collateral damage of that lesson. The party walks through this damage on their way to a fortune teller, and the weight of it should follow them.

## Why It Matters

Without this story, the party might believe they are the first people who ever tried. This story makes clear they are not. The village of Barovia is a monument to previous failures. Understanding this transforms the stakes: the party is not fighting Strahd for the first time. They are trying to succeed where everyone before them did not. The Tser Pool arrival then becomes meaningful as a counterpoint — survival is possible here, but only through a compromise the party does not yet understand.

## Connections

Follows from: `story.arrival-in-barovia` (the party must be established in Barovia first)

Leads to: `story.tarokka-reading` (Tser Pool is the entry point to Madam Eva)

Foreshadows: `story.gather-the-allies` (Van Richten, the next great hunter, will have to reckon with the same lesson Doru embodies)
