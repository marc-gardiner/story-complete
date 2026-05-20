```json
{
  "id": "story.argynvostholt",
  "type": "story",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "tags": ["curse-of-strahd", "wilderness", "argynvostholt"],
  "story_type": "side-quest",
  "character": "character.adventuring-party",
  "scenes": [
    "scene.argynvostholt-arrival",
    "scene.meeting-vladimir-horngaard",
    "scene.dragon-skull-quest",
    "scene.argynvost-beacon-lit"
  ],
  "entry_conditions": [
    { "condition": "The party has learned of the Order of the Silver Dragon and the beacon that once shone from Argynvostholt" }
  ],
  "world_effects": [
    "Vladimir Horngaard's stance is revealed",
    "The dragon skull is recovered from Castle Ravenloft or remains there",
    "condition.dragon-skull-restored is produced if the skull is returned"
  ],
  "connections": {
    "follows_from": ["story.vallaki-politics"],
    "leads_to": ["story.assault-on-castle-ravenloft"],
    "contrasts_with": [],
    "foreshadows": ["story.assault-on-castle-ravenloft"]
  },
  "emotional_arc": [
    { "scene": "scene.argynvostholt-arrival", "beat": "The mansion is beautiful in the way ruins are beautiful — the architecture of something that mattered is still visible beneath the rot, and the ghostly knights who wander it are still trying to be what they were" },
    { "scene": "scene.meeting-vladimir-horngaard", "beat": "Vladimir does not want Strahd destroyed; he wants Strahd to suffer, and Strahd can only suffer if Strahd is alive — the party encounters a man so consumed by his own grief and hatred that he has become an obstacle to the very cause he died serving" },
    { "scene": "scene.dragon-skull-quest", "beat": "The skull is in Castle Ravenloft — retrieving it means going where the party is not yet ready to go, or choosing to come back here later; the quest hangs open as a promise the party makes to a dead dragon whose knights are still waiting" }
  ]
}
```

# Story: Argynvostholt

The silver dragon Argynvost built his fortress in the Barovian mountains and died defending it against Strahd's conquest. His Order of the Silver Dragon died with him. The revenants who haunt Argynvostholt are not traditional undead — they are knights who refused to rest because their mission was unfinished. Their commander, Vladimir Horngaard, has twisted that mission into something that actively serves Strahd's interests: he wants Strahd to endure in torment, which means he will oppose anyone trying to kill him. Argynvost's skull sits in Castle Ravenloft as a trophy. Restoring it to the mansion's beacon would free the knights to rest and light a signal visible across all of Barovia — but Vladimir will not ask for that, because restoration means the end of his rage.

## Scenes

1. `scene.argynvostholt-arrival` — The party enters the ruined mansion and meets the ghostly remnants of the Order of the Silver Dragon
2. `scene.meeting-vladimir-horngaard` — The party confronts Vladimir Horngaard and learns the full complexity of his stance
3. `scene.dragon-skull-quest` — The party learns that Argynvost's skull is in Castle Ravenloft and must plan how to recover it

## What This Story Is About

Grief as obstruction. Vladimir Horngaard is not the villain of this story. He was a great knight who watched everything he loved destroyed by the same evil the party is trying to defeat. His refusal to support Strahd's death is irrational and self-defeating, but it is also completely comprehensible: he has organized his entire afterlife around the certainty that Strahd should suffer, and Strahd cannot suffer if he is dead. This is what unprocessed grief does when it is given centuries and undead persistence — it becomes indistinguishable from malice from the outside.

## Why It Matters

Restoring Argynvost's beacon is one of the most significant acts of mercy available in the campaign. The signal it produces is visible across all of Barovia and gives the land's people something they have not had in four hundred years: a visible sign that hope is not extinct. It also represents a complete arc — the knights finally at rest, the dragon finally honored — that is narratively satisfying in a campaign that does not offer many clean endings. The requirement that the skull be retrieved from the castle also integrates this side story with the final confrontation in a way that makes the assault on Ravenloft more than just a fight.

## Connections

Follows from: `story.vallaki-politics` (the party learns of Argynvostholt from contacts or exploration)

Leads to: `story.assault-on-castle-ravenloft` (the skull retrieval is accomplished during the castle assault)

Foreshadows: `story.assault-on-castle-ravenloft` (the dragon skull quest is one of the reasons the party must enter the castle)
