```json
{
  "id": "story.krezk-and-the-abbey",
  "type": "story",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "tags": ["curse-of-strahd", "krezk", "the-abbot"],
  "story_type": "core-journey",
  "character": "character.adventuring-party",
  "scenes": [
    "scene.krezk-arrival",
    "scene.meeting-the-abbot",
    "scene.vasilka-revealed",
    "scene.abbot-bargain-concluded"
  ],
  "entry_conditions": [
    { "condition": "The party has passed through or beyond Vallaki" }
  ],
  "world_effects": [
    "The Abbot's project is known to the party",
    "The party has been offered a boon or refused one",
    "The mongrelfolk of the Abbey have been seen"
  ],
  "connections": {
    "follows_from": ["story.festival-of-the-blazing-sun"],
    "leads_to": ["story.collect-the-artifacts"],
    "contrasts_with": [],
    "foreshadows": ["story.assault-on-castle-ravenloft"]
  },
  "emotional_arc": [
    { "scene": "scene.krezk-arrival", "beat": "Krezk is quieter than Vallaki, its walls lower, its people more resigned than frightened — the party arrives and feels not safety but the absence of the particular tension they just left, which is not the same thing" },
    { "scene": "scene.meeting-the-abbot", "beat": "The Abbot is serene, powerful, and wrong in a way that is much harder to argue with than the Baron's fearful tyranny — he has been in Barovia so long that he has absorbed its distortions without noticing" },
    { "scene": "scene.vasilka-revealed", "beat": "Seeing Vasilka — the perfect bride the Abbot is constructing for Strahd from the bodies of the mongrelfolk — is the moment the party understands that good intentions, without wisdom, produce monsters" }
  ]
}
```

# Story: Krezk and the Abbey

West of Vallaki, past the winery crossroads, sits Krezk — a walled village that has survived where others failed by staying small and staying quiet. Above it, the Abbey of Saint Markovia once housed healers and holy people; now it houses the Abbot, a deva who descended from the heavens and has been here so long he has started to think like Barovia. His project — constructing a perfect bride for Strahd from the flesh of the mongrelfolk who serve him — is not malicious. It is the product of a genuinely benevolent being who has lost the capacity for moral judgment through centuries of isolation in a cursed land. The party meets a fallen angel and must decide what to do with the fact that he can still help them.

## Scenes

1. `scene.krezk-arrival` — The party enters the walled village of Krezk and learns what life looks like at the western edge of Barovia
2. `scene.meeting-the-abbot` — The party ascends to the Abbey and meets the deva who has watched over this place for longer than the village can remember
3. `scene.vasilka-revealed` — The Abbot's work is made visible; the party sees Vasilka and understands the cost of his commitment to a flawed plan

## What This Story Is About

What happens to goodness in the absence of wisdom. The Abbot came to Barovia to help. He is still trying to help. The method he has chosen — give Strahd what he wants, so Strahd leaves Barovia alone — is not wrong in the way the Baron is wrong or Lady Wachter is wrong. It is wrong the way a right answer to the wrong question is wrong. He has been in Barovia so long that Strahd's reality has become his reality, and his solution is perfectly calibrated to that reality. The horror of this story is not that someone evil is doing something evil; it is that someone good has spent centuries becoming unable to see clearly.

## Why It Matters

The Abbot is one of the few beings in Barovia with power that can genuinely assist the party. He can restore equipment, cure curses, and provide sanctuary. The question of whether to engage with him — knowing what he is doing with the mongrelfolk — forces the party to confront the same pragmatic compromise that Lady Wachter embodied in Vallaki, but at higher stakes. Krezk also represents the western terminus of the party's exploration before they turn back toward the artifact hunt; arriving here marks the moment the campaign's momentum shifts from gathering information to gathering power.

## Connections

Follows from: `story.festival-of-the-blazing-sun` (the party moves west after the Vallaki crisis)

Leads to: `story.collect-the-artifacts` (Krezk visited, the party turns toward the artifact hunt in earnest)

Foreshadows: `story.assault-on-castle-ravenloft` (the Abbot's offer — if the party brings Strahd a bride — is a foreshadowing of the confrontation ahead)
