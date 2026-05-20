```json
{
  "id": "story.ruins-of-berez",
  "type": "story",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "tags": ["curse-of-strahd", "wilderness", "baba-lysaga"],
  "story_type": "side-quest",
  "character": "character.adventuring-party",
  "scenes": [
    "scene.ruins-of-berez-approach",
    "scene.baba-lysaga-confrontation"
  ],
  "entry_conditions": [
    { "condition": "The party knows that one of the winery gems is held by a witch in the southern swamps" }
  ],
  "world_effects": [
    "Baba Lysaga is defeated or driven off",
    "The third winery gem is recovered or permanently lost",
    "The history of Berez and Strahd's destruction of it is known"
  ],
  "connections": {
    "follows_from": ["story.wizard-of-wines"],
    "leads_to": ["story.wizard-of-wines"],
    "contrasts_with": [],
    "foreshadows": ["story.assault-on-castle-ravenloft"]
  },
  "emotional_arc": [
    { "scene": "scene.ruins-of-berez-approach", "beat": "Berez is not an abandoned town — it is a drowned one, deliberately destroyed by Strahd centuries ago because a woman named Marina lived there and her beauty reminded him of Tatyana; the party walks through the ruins of an entire community that died for a private obsession" },
    { "scene": "scene.baba-lysaga-confrontation", "beat": "Baba Lysaga has been here since before the flooding, has made herself into something monstrous in order to serve a master who barely registers her existence, and seems to find that arrangement acceptable — the encounter is disturbing precisely because her devotion is genuine" }
  ]
}
```

# Story: The Ruins of Berez

South of Vallaki, where the Luna River floods out into brackish marshland, the ruined village of Berez sinks slowly into the swamp. Strahd flooded it centuries ago — deliberately, personally — because a woman named Marina lived there and her face reminded him of Tatyana. Baba Lysaga has made the ruins her home, having been here since before Strahd arrived and outlasted the flooding through sheer tenacity and dark magic. She believes herself to be Strahd's mother in some metaphysical sense, and she protects her territory with extraordinary violence. One of the three gems stolen from the Wizard of Wines is in her possession, and the party must take it back.

## Scenes

1. `scene.ruins-of-berez-approach` — The party travels into the southern swamplands and discovers the history of Berez
2. `scene.baba-lysaga-confrontation` — The party faces Baba Lysaga in her flooded home and fights for the stolen winery gem

## What This Story Is About

The archaeology of Strahd's obsession. Berez exists as ruins because of Tatyana — because Strahd's grief and love and possessiveness overflowed their bounds in the late eleventh century and drowned a town. The party arrives and wades through the physical evidence of what it costs to be loved by the wrong person at the wrong intensity. Baba Lysaga is the other thread of this story: a woman who has organized her entire existence around proximity to power that does not reciprocate her devotion. She is what happens when you build a life around being necessary to someone who does not need you.

## Why It Matters

The Berez ruins are one of the few places in Barovia where Strahd's history is visible as physical consequence rather than oral tradition. The party learns something about what he is capable of — not in combat, but in private grief — that reframes the final confrontation. Defeating him in the castle is one thing; understanding that he drowned an entire village because someone there had the wrong face is another. This story also completes the Wizard of Wines quest chain, ensuring the Martikov family can restore the winery and continue producing wine for Barovia's population.

## Connections

Follows from: `story.wizard-of-wines` (the party is sent to Berez to recover the stolen gem)

Leads to: `story.wizard-of-wines` (the recovered gem is returned to complete the winery restoration)

Foreshadows: `story.assault-on-castle-ravenloft` (the Tatyana obsession that destroyed Berez is the same obsession the party will confront in the castle's final act)
