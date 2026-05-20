```json
{
  "id": "story.werewolf-den",
  "type": "story",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "tags": ["curse-of-strahd", "wilderness", "werewolves"],
  "story_type": "side-quest",
  "character": "character.adventuring-party",
  "scenes": [
    "scene.lake-zarovich-crossing",
    "scene.werewolf-den-infiltration",
    "scene.children-rescued"
  ],
  "entry_conditions": [
    { "condition": "The party has learned that children are being held by werewolves in the mountains" }
  ],
  "world_effects": [
    "Kiril Stoyanovich's pack is defeated, bargained with, or fled from",
    "Captive children are freed or abandoned",
    "The lycanthropy risk in Barovia is reduced or unchanged"
  ],
  "connections": {
    "follows_from": ["story.vallaki-politics"],
    "leads_to": ["story.gather-the-allies"],
    "contrasts_with": [],
    "foreshadows": []
  },
  "emotional_arc": [
    { "scene": "scene.lake-zarovich-crossing", "beat": "The lake crossing toward the mountains is the journey away from everything familiar in Barovia — the town, the roads, the relative legibility of human-shaped suffering — and into the parts of the land that have stopped pretending to be organized around human experience" },
    { "scene": "scene.werewolf-den-infiltration", "beat": "Kiril's pack contains both willing predators and people who were bitten and had no choice — the party must navigate the moral difference between these two populations while trying to find the children without triggering a full assault" }
  ]
}
```

# Story: The Werewolf Den

North of Vallaki, where the mountains drop toward Lake Zarovich, Kiril Stoyanovich leads a pack of werewolves that serves Strahd's will. The pack has been collecting victims — some taken from the roads, some from villages, some are children the party has heard are missing. Reaching the den requires crossing Lake Zarovich and climbing into the mountain caves where the pack makes its home. What the party finds inside is morally complicated: Kiril's true believers, people who were bitten and became wolves against their will, and the captive children who are being kept as future pack members. Getting the children out means navigating all three populations.

## Scenes

1. `scene.lake-zarovich-crossing` — The party crosses the cold lake toward the mountain passes that lead to the werewolf den
2. `scene.werewolf-den-infiltration` — The party enters the den, locates the captive children, and must extract them

## What This Story Is About

Complicity and culpability within a system of predation. Kiril's pack is not a unified evil — it is a hierarchy of consent. Some wolves chose this. Some had it thrust upon them and have been adapting to the only community available to them. The party cannot treat the den as a single moral category without doing harm to people who are already victims of the same curse they are living in. The children represent the future of that cycle: if they are not freed, they will be bitten, and then they will be part of it. Freeing them is urgent; understanding what the pack is requires slowing down.

## Why It Matters

The werewolf den is one of the few locations in Barovia where the party confronts predation that is partially involuntary. It raises the same question the Doru confrontation raised in miniature: what do you do with someone who is a monster because something else made them one? Resolving the den also removes a persistent threat from the roads around Vallaki and reduces the general lycanthropy risk for Barovia's population — another small, real improvement in a campaign about the difficulty of real improvement.

## Connections

Follows from: `story.vallaki-politics` (the party hears about missing people and children on the roads)

Leads to: `story.gather-the-allies` (the resolution of the den affects the party's standing with the broader Barovian population)
