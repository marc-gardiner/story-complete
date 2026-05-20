```json
{
  "id": "story.arabelle-and-the-vistani",
  "type": "story",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "tags": ["curse-of-strahd", "vallaki", "vistani"],
  "story_type": "side-quest",
  "character": "character.adventuring-party",
  "scenes": [
    "scene.arabelle-missing",
    "scene.arabelle-found"
  ],
  "entry_conditions": [
    { "condition": "The party has met the Vistani outside Vallaki" }
  ],
  "world_effects": [
    "Arabelle is returned to Luvash, or protected elsewhere",
    "Van Richten's cover is further compromised",
    "Arrigal's treachery is suspected or confirmed"
  ],
  "connections": {
    "follows_from": ["story.vallaki-politics"],
    "leads_to": ["story.gather-the-allies"],
    "contrasts_with": [],
    "foreshadows": ["story.van-richten-unmasked"]
  },
  "emotional_arc": [
    { "scene": "scene.arabelle-missing", "beat": "Luvash's grief at his daughter's disappearance is total and unguarded — among people who have learned to hide most things from outsiders, this rawness is its own kind of trust, and the party feels the weight of it" },
    { "scene": "scene.arabelle-found", "beat": "Finding Arabelle reveals Van Richten's lie — he hid her to protect her from Arrigal's treachery, but he hid her from her father too, and the ethics of that choice are not clean; the party carries the knowledge of what he did and must decide what to do with it" }
  ]
}
```

# Story: Arabelle and the Vistani

Luvash's young daughter Arabelle is missing from the Vistani camp outside Vallaki, and her father is grief-fractured in a way that makes the other Vistani uncomfortable to witness. The trail leads the party into contact with Rictavio — the mysterious carnival master from the Blue Water Inn — and reveals that Van Richten has been hiding Arabelle for her own protection. The reason for that protection implicates Arrigal, her own uncle, as an informant for Strahd. Returning Arabelle to her father closes one wound. The knowledge of what Arrigal is opens another.

## Scenes

1. `scene.arabelle-missing` — The party learns of the missing Vistani girl from her desperate father Luvash
2. `scene.arabelle-found` — The party locates Arabelle in Van Richten's care and learns why she was hidden

## What This Story Is About

Protection and deception. Van Richten's instinct to hide Arabelle is not wrong — Arrigal really is feeding information to Strahd. But hiding a child from her father is its own harm, and Van Richten's certainty that he knows best costs Luvash days of anguish. The party is caught between two people who both believe they are acting in Arabelle's interest. What makes this story interesting is that both of them might be right, and the party has to live with the ambiguity of a rescue that was also an abduction.

## Why It Matters

This story connects two threads that the party might otherwise treat as separate: the Vistani political situation (Arrigal's treachery) and the Van Richten subplot (his presence in Vallaki is already dangerous to his mission). By resolving this quest, the party is pulled further into both. Arrigal's confirmed treachery becomes relevant when the party tries to ally with the Vistani in `story.gather-the-allies`. Van Richten's exposure becomes relevant in `story.van-richten-unmasked`. The story plants both seeds with one action.

## Connections

Follows from: `story.vallaki-politics` (the party must know the Vistani camp outside Vallaki)

Leads to: `story.gather-the-allies` (Arrigal's role as Strahd's informant must be navigated when building alliances)

Foreshadows: `story.van-richten-unmasked` (the party has already interacted with Van Richten's secret before they fully understand who he is)
