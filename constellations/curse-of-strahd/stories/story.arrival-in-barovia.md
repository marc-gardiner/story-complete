```json
{
  "id": "story.arrival-in-barovia",
  "type": "story",
  "version": "1.0",
  "status": "draft",
  "owned_by": "curse-of-strahd",
  "tags": ["curse-of-strahd", "arrival", "introduction"],
  "story_type": "introduction",
  "character": "character.adventuring-party",
  "scenes": [
    "scene.entering-svalich-woods",
    "scene.village-of-barovia-arrival",
    "scene.meeting-ireena-and-ismark",
    "scene.strahd-first-invitation",
    "scene.departure-to-vallaki"
  ],
  "entry_conditions": [
    { "condition": "The party has been drawn into Barovia through unknown means" }
  ],
  "world_effects": [
    "The party has entered the cursed realm of Barovia",
    "The party knows they cannot leave without addressing Strahd",
    "Ireena Kolyana is now a known ally to the party",
    "Strahd von Zarovich is aware of the party's arrival and has claimed interest in them",
    "The party has been directed toward Vallaki as a place of relative safety"
  ],
  "connections": {
    "follows_from": [],
    "leads_to": ["story.tarokka-reading"],
    "contrasts_with": [],
    "foreshadows": ["story.assault-on-castle-ravenloft"]
  },
  "emotional_arc": [
    { "scene": "scene.entering-svalich-woods", "beat": "The party discovers that the world they knew has an edge — and they have just stepped over it without being able to step back" },
    { "scene": "scene.village-of-barovia-arrival", "beat": "The party sees for the first time what it looks like when an entire people has given up — and feels the discomfort of being the only ones who do not yet know they should" },
    { "scene": "scene.meeting-ireena-and-ismark", "beat": "The party is given a face for the suffering — Ireena's situation transforms the abstract danger of Barovia into a specific, personal obligation" },
    { "scene": "scene.strahd-first-invitation", "beat": "The party learns they were never anonymous here — Strahd has been watching since they arrived, and his invitation is a reminder that they are guests in his world, not intruders" },
    { "scene": "scene.departure-to-vallaki", "beat": "The party stops trying to find a way out and starts moving toward the thing they must face — the passive state of being lost gives way to the active state of choosing a direction" }
  ]
}
```

# Story: Arrival in Barovia

The party crosses the threshold into Barovia and meets the key NPCs who will shape their journey. This is the introduction to the world—dark, constrained, and ruled by Strahd's will. By the end of this story, the party knows three things: they cannot leave, they must confront Strahd, and they have at least one ally in Ireena.

## Scenes

1. `scene.entering-svalich-woods` — The party passes through the mist-shrouded forest and enters Barovia
2. `scene.village-of-barovia-arrival` — The party finds the first settlement and its fear-struck people
3. `scene.meeting-ireena-and-ismark` — The party meets Ireena and learns of Strahd's pursuit
4. `scene.strahd-first-invitation` — Strahd acknowledges the party's arrival with a dark invitation
5. `scene.departure-to-vallaki` — The party chooses to journey toward Vallaki

## What This Story Is About

Thresholds and choices. The party enters a world fundamentally different from their own and must decide whether to flee (impossible) or stay and fight (dangerous). Ireena becomes the emotional center—protecting her is impossible, yet the party feels compelled to try. Strahd's presence is felt throughout: he is watching, amused, and confident.

## Why It Matters

This story establishes the core tension of the campaign: Strahd holds all the cards in Barovia, yet the party has just entered the game. Every subsequent story builds on the relationships and world-knowledge created here.

## Connections

Leads to: `story.tarokka-reading` (the party's next act is to seek guidance)

Foreshadows: `story.assault-on-castle-ravenloft` (the ultimate confrontation with Strahd)
