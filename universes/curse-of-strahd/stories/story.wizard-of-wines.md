```json
{
  "id": "story.wizard-of-wines",
  "type": "story",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "tags": ["curse-of-strahd", "wilderness", "winery"],
  "story_type": "core-journey",
  "character": "character.adventuring-party",
  "scenes": [
    "scene.winery-quest-start",
    "scene.yester-hill-ritual",
    "scene.winery-cleared"
  ],
  "entry_conditions": [
    { "condition": "The party has encountered the Martikov family or heard that the winery has been taken" }
  ],
  "world_effects": [
    "The Wizard of Wines is restored or permanently lost to the druids",
    "condition.winery-restored is produced on success",
    "The Martikovs (wereravens) are now allies"
  ],
  "connections": {
    "follows_from": ["story.vallaki-politics"],
    "leads_to": ["story.ruins-of-berez", "story.krezk-and-the-abbey"],
    "contrasts_with": [],
    "foreshadows": []
  },
  "emotional_arc": [
    { "scene": "scene.winery-quest-start", "beat": "The Martikov family's appeal is simple and human: their home has been taken and they cannot take it back alone; the party is asked to help not because they are heroes but because they are here and they are capable" },
    { "scene": "scene.yester-hill-ritual", "beat": "The druids on Yester Hill are performing a ritual to strengthen Strahd through Barovia's own landscape — the party disrupts it and feels for a moment like they have struck directly at the source of Barovia's corruption" },
    { "scene": "scene.winery-cleared", "beat": "Clearing the winery is a small restoration in a land of loss — the Martikovs return to their home and the wine will flow again, and this modest victory feels disproportionately meaningful precisely because nothing in Barovia ever gets fixed" }
  ]
}
```

# Story: The Wizard of Wines

The Wizard of Wines is Barovia's only winery, and its wine is one of the few comforts available to a population that has almost nothing else. The Martikov family — wereravens who have operated the winery for generations — have been driven out by druids and blights serving Strahd's interests. The party is asked to help reclaim it. This involves clearing the winery itself and disrupting the ritual at Yester Hill that is feeding power back into Strahd's domain. It is not a glamorous quest. The reward is wine, the beneficiaries are tired people who just want their home back, and the victory is local and tangible and real — which in Barovia is worth more than it sounds.

## Scenes

1. `scene.winery-quest-start` — The Martikovs brief the party on what has happened to their home and what they need
2. `scene.yester-hill-ritual` — The party disrupts the druidic ritual at Yester Hill that is strengthening Strahd's grip on the land
3. `scene.winery-cleared` — The party drives out the blights and druids; the Martikovs return home

## What This Story Is About

Small acts of resistance. The Wizard of Wines quest is not about stopping Strahd. It is about giving a family their home back and keeping the wine flowing in a land that runs on despair. The Martikovs are not powerful people — they are farmers and smugglers who happen to be wereravens — and their gratitude is genuine and modest. The Yester Hill disruption matters strategically, but the emotional truth of this story is the return: the moment the Martikovs walk back into their winery and begin assessing the damage and starting repairs. Restoration, even small restoration, is an act of defiance in Strahd's domain.

## Why It Matters

The Martikov alliance is one of the campaign's more practically useful relationships. Wereravens make excellent scouts, can carry messages across the domain, and have an intelligence network covering much of Barovia. The party gains this by doing something simple and good. The winery restoration also produces a tangible change in the world state — wine returns to Barovia's taverns and inns — that the party can observe as they travel. This kind of visible consequence is rare in the campaign and reinforces that their actions matter.

## Connections

Follows from: `story.vallaki-politics` (the party learns of the winery's fall from contacts in Vallaki)

Leads to: `story.ruins-of-berez` (one stolen gem was taken to Berez; the winery cannot be fully restored without it), `story.krezk-and-the-abbey` (the winery is on the western road)
