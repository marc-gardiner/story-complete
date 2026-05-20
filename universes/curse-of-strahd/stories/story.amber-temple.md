```json
{
  "id": "story.amber-temple",
  "type": "story",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "tags": ["curse-of-strahd", "amber-temple", "dark-powers"],
  "story_type": "core-journey",
  "character": "character.adventuring-party",
  "scenes": [
    "scene.kasimir-approaches-party",
    "scene.amber-temple-entry",
    "scene.amber-sarcophagus-temptation",
    "scene.amber-temple-escape"
  ],
  "entry_conditions": [
    { "condition": "The party has encountered Kasimir Velikov and accepted his guidance to the Amber Temple" }
  ],
  "world_effects": [
    "condition.amber-temple-accessed is produced",
    "Kasimir's sister Patrina's fate is resolved",
    "One or more party members may carry a dark gift",
    "The party understands how Strahd became what he is"
  ],
  "connections": {
    "follows_from": ["story.krezk-and-the-abbey"],
    "leads_to": ["story.assault-on-castle-ravenloft"],
    "contrasts_with": [],
    "foreshadows": []
  },
  "emotional_arc": [
    { "scene": "scene.kasimir-approaches-party", "beat": "Kasimir's request is unusual in the campaign — he is not asking the party to help Barovia; he is asking them to help him specifically, for his own purposes; his transparency about this self-interest is disarming" },
    { "scene": "scene.amber-temple-entry", "beat": "The temple is not dark in the way Death House was dark — it is old and cold and patient, a place that has been offering its gifts since before Strahd was born, and the scale of it makes the party feel very small" },
    { "scene": "scene.amber-sarcophagus-temptation", "beat": "The vestiges offer real power in exchange for something real — the temptation is not trivial, and the party that refuses must refuse with full awareness of what they are giving up, not out of ignorance" },
    { "scene": "scene.amber-temple-escape", "beat": "Leaving the temple feels like surfacing — the knowledge of what Strahd did here, what he traded and what he became, changes the shape of the final confrontation in the party's minds from an impossible fight to a comprehensible one" }
  ]
}
```

# Story: The Amber Temple

High in the Barovian mountains, buried under snow and centuries of secrecy, the Amber Temple has been sealed since before Strahd first arrived in Barovia. It is older than the land's curse, older than the name Zarovich, older than almost anything the party has encountered. Inside its amber sarcophagi, the vestiges of dead, nameless gods offer gifts to those who ask — and Strahd asked, four centuries ago, and received something that cost him his mortality and his soul. Kasimir Velikov, the dusk elf, needs to enter the temple to resurrect his sister Patrina. The party needs to enter it to understand what they are actually fighting. The Amber Temple is where the campaign's backstory becomes present-tense reality.

## Scenes

1. `scene.kasimir-approaches-party` — The dusk elf sage offers to guide the party to the Amber Temple in exchange for their help with his own purpose
2. `scene.amber-temple-entry` — The party enters the ancient structure and begins to understand its age and its nature
3. `scene.amber-sarcophagus-temptation` — The vestiges of dark powers offer the party gifts; they must decide what, if anything, they are willing to accept
4. `scene.amber-temple-escape` — The party extracts themselves from the temple's dangers with the knowledge they came for

## What This Story Is About

The original transaction. The Amber Temple exists to explain Strahd — not excuse him, but explain him. He came here as a living man who had grown old in service of something and felt cheated by mortality. The vestiges offered him what he wanted. He accepted. The party walks through the evidence of that choice and must reckon with the fact that every dark gift offered is a version of the same deal Strahd made. The temptation scenes work because the party genuinely might need what is being offered. The question is whether they can see the cost clearly enough to choose.

## Why It Matters

The Amber Temple is the campaign's deepest layer of backstory, and accessing it produces `condition.amber-temple-accessed` which the assault on Castle Ravenloft depends on. Beyond the mechanical unlock, the temple fundamentally changes how the party understands Strahd: he was not born a monster, he chose to become one, and the choice had a grammar that the party can now read. This reframes the final confrontation as something more than a monster hunt — it is a reckoning with what choices cost and whether they can be undone.

## Connections

Follows from: `story.krezk-and-the-abbey` (the party has reached the western edge of Barovia and is ready to go deeper)

Leads to: `story.assault-on-castle-ravenloft` (the knowledge gained here is necessary before the castle)
