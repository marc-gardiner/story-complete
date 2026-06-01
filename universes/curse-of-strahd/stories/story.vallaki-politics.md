```json
{
  "id": "story.vallaki-politics",
  "type": "story",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "tags": ["curse-of-strahd", "vallaki", "politics"],
  "story_type": "core-journey",
  "character": "character.adventuring-party",
  "scenes": [
    "scene.vallaki-arrival",
    "scene.blinsky-toy-shop",
    "scene.izek-confronts-ireena",
    "scene.meeting-baron-vallakovich",
    "scene.festival-preparations",
    "scene.meeting-lady-wachter",
    "scene.wachter-offers-alliance",
    "scene.vallaki-political-resolution"
  ],
  "entry_conditions": [
    { "condition": "The party has been directed to Vallaki as a place of relative safety" }
  ],
  "world_effects": [
    "The party has established a political position in Vallaki",
    "The Baron's rule is reinforced or under threat",
    "Lady Wachter's alliance offer is accepted, rejected, or pending"
  ],
  "connections": {
    "follows_from": ["story.arrival-in-barovia"],
    "leads_to": ["story.bones-of-st-andral", "story.festival-of-the-blazing-sun", "story.van-richten-unmasked", "story.arabelle-and-the-vistani"],
    "contrasts_with": [],
    "foreshadows": ["story.festival-of-the-blazing-sun"]
  },
  "emotional_arc": [
    { "scene": "scene.vallaki-arrival", "beat": "The party arrives expecting shelter and finds instead a different kind of oppression — Vallaki's gates are guarded, its streets tense, its people performing mandatory happiness under threat of the stocks" },
    { "scene": "scene.blinsky-toy-shop", "beat": "The dolls make Strahd's obsession with Ireena feel documented and physical — someone has been cataloguing her face for decades, long enough to span her lifetime, and the Vistani delivery arrangement names the network" },
    { "scene": "scene.izek-confronts-ireena", "beat": "Izek's reaction to Ireena rewrites everything the party thought they understood about the dolls — this is not Strahd's obsession, it is something older and stranger, and the danger it represents does not come from above" },
    { "scene": "scene.meeting-baron-vallakovich", "beat": "The Baron is not a monster; he is a frightened man who has constructed an elaborate lie that happiness can ward off Strahd — his delusion is sympathetic right up to the moment it becomes dangerous" },
    { "scene": "scene.festival-preparations", "beat": "The party is pressed into the machinery of the Baron's festivals and forced to decide how much they will cooperate with a system that is wrong but not quite wrong enough to be worth destroying immediately" },
    { "scene": "scene.meeting-lady-wachter", "beat": "Lady Wachter is everything the Baron is not — clear-eyed, pragmatic, willing to say the hard things — and her willingness to deal with a devil undermines the comfort her clarity provides" },
    { "scene": "scene.wachter-offers-alliance", "beat": "The alliance offer crystallizes the moral geometry of Vallaki: the party can back the deluded tyrant, the clever devil-worshipper, or neither — and neither means staying in the crossfire" }
  ]
}
```

# Story: Vallaki — Politics and Persecution

The party arrives in Vallaki hoping for safety and finds instead a town in the grip of mandatory optimism. Baron Vargas Vallakovich has decreed that happiness will protect Vallaki from Strahd — anyone who disputes this is placed in the stocks. His festivals are compulsory, his enforcement is real, and his logic, while wrong, is not quite irrational given what he is trying to keep out. Across the social divide, Lady Fiona Wachter operates in quiet opposition, offering the party an alliance that comes with its own moral cost. Between the Baron's fearful authoritarianism and Wachter's cold pragmatism, the party must find where they stand.

## Scenes

1. `scene.vallaki-arrival` — The party passes through Vallaki's gates into a town vibrating with suppressed fear
2. `scene.meeting-baron-vallakovich` — The Baron explains his philosophy; the party sees the stocks
3. `scene.festival-preparations` — The party is caught up in the compulsory machinery of the next festival
4. `scene.meeting-lady-wachter` — The party encounters Wachter's household and her very different worldview
5. `scene.wachter-offers-alliance` — Lady Wachter makes her proposal explicit; the party must respond

## What This Story Is About

Authority and accommodation. Every authority figure in Vallaki is wrong in a distinctive way. The Baron mistakes performance for protection. Wachter mistakes realism for wisdom and ends up a devil's servant. The party arrives carrying whatever moral framework they came with, and Vallaki immediately applies pressure to it from both directions. The story is not about defeating either faction — it is about the party figuring out what kind of actors they want to be in a system that is already broken.

## Why It Matters

Vallaki is where the campaign slows down long enough to let its NPCs breathe. The Baron and Lady Wachter are not obstacles or tools — they are people whose decisions have shaped a town over years, and the party has arrived in the middle of that history. The choices the party makes here determine the political landscape for the remainder of the Vallaki arc and set the conditions for the festival crisis that is coming. This story also introduces the first extended NPC relationships the party will have to actively manage.

## Connections

Follows from: `story.arrival-in-barovia` (Ismark directed the party here as a place of safety)

Leads to: `story.bones-of-st-andral` (the church is in Vallaki), `story.festival-of-the-blazing-sun` (the festival crisis follows from the politics established here), `story.van-richten-unmasked` (Rictavio is staying at the Blue Water Inn), `story.arabelle-and-the-vistani` (the Vistani camp is outside Vallaki's walls)

Foreshadows: `story.festival-of-the-blazing-sun` (the tensions established here come to a head at the festival)
