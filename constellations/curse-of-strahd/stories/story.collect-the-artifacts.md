```json
{
  "id": "story.collect-the-artifacts",
  "type": "story",
  "version": "1.0",
  "status": "draft",
  "owned_by": "curse-of-strahd",
  "tags": ["curse-of-strahd", "artifacts", "quest"],
  "story_type": "artifact-hunt",
  "character": "character.adventuring-party",
  "scenes": [
    "scene.locating-holy-symbol",
    "scene.retrieving-sunsword",
    "scene.retrieving-tome-of-strahd",
    "scene.artifacts-assembled"
  ],
  "entry_conditions": [
    { "source": "scene.tarokka-reading", "outcome": "holy-symbol-location-known" },
    { "source": "scene.tarokka-reading", "outcome": "sunsword-location-known" },
    { "source": "scene.tarokka-reading", "outcome": "tome-location-known" }
  ],
  "world_effects": [
    "holy-symbol-acquired: The party holds the holy symbol of Ravenloft",
    "sunsword-acquired: The party holds the legendary Sunsword",
    "tome-acquired: The party holds the Tome of Strahd and knows his weaknesses",
    "all-artifacts-held: All three artifacts are now in the party's possession",
    "The party is now prepared to confront Strahd with the means to defeat him"
  ],
  "connections": {
    "follows_from": ["story.tarokka-reading"],
    "leads_to": ["story.assault-on-castle-ravenloft"],
    "contrasts_with": [],
    "foreshadows": []
  },
  "emotional_arc": [
    { "scene": "scene.locating-holy-symbol", "beat": "Recovering a sacred object in a land that has forgotten the divine is an act of defiance — the party feels, perhaps for the first time, that they are fighting back rather than surviving" },
    { "scene": "scene.retrieving-sunsword", "beat": "The Sunsword's light is a declaration — the party feels both the power of what they hold and the exposure of having announced themselves to Strahd beyond any possibility of stealth or retreat" },
    { "scene": "scene.retrieving-tome-of-strahd", "beat": "Reading Strahd's own history complicates the mission — the party gains the tactical knowledge they need while simultaneously losing the simple certainty of fighting a monster, not a man" },
    { "scene": "scene.artifacts-assembled", "beat": "The moment of completion carries a quiet dread alongside the pride — the party has no more preparation left to do and no more reasons to wait, and the last comfortable delay has ended" }
  ]
}
```

# Story: Collect the Artifacts

The party travels Barovia to find and retrieve the three artifacts revealed by the Tarokka reading. Each artifact is powerfully guarded—by location, by magic, by Strahd's servants, or by the artifact's own nature. This story is a series of quests that test the party's resolve and ingenuity.

## Scenes

1. `scene.locating-holy-symbol` — Finding the first artifact
2. `scene.retrieving-sunsword` — Claiming the legendary blade
3. `scene.retrieving-tome-of-strahd` — Obtaining Strahd's journal and the knowledge it contains
4. `scene.artifacts-assembled` — The party confirms they have all three

## What This Story Is About

Preparation and sacrifice. Each artifact must be earned through facing dangers that are as much about character as about combat. The party will be tested and will lose people or resources in the gathering. By the end, they will be depleted but also transformed—they are no longer refugees running from Strahd, but warriors with the means to end him.

## Why It Matters

These artifacts are non-negotiable for victory. Without them, the party cannot defeat Strahd. The story of gathering them is the story of becoming ready for the final confrontation.

## Connections

Follows from: `story.tarokka-reading` (the reading reveals artifact locations)

Leads to: `story.assault-on-castle-ravenloft` (the party now has the means to win)

## Entry Conditions

This story cannot begin until the party has had the Tarokka reading and knows where each artifact is. All three artifact locations must be known before the quest begins—you cannot seek an artifact if you do not know where to look.
