```json
{
  "id": "story.old-bonegrinder",
  "type": "story",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "tags": ["curse-of-strahd", "wilderness", "hags"],
  "story_type": "side-quest",
  "character": "character.adventuring-party",
  "scenes": [
    "scene.old-bonegrinder-approach",
    "scene.dream-pastry-trap",
    "scene.morgantha-confrontation"
  ],
  "entry_conditions": [
    { "condition": "The party is traveling the roads of Barovia and encounters a woman selling pastries" }
  ],
  "world_effects": [
    "Morgantha is defeated or her operation bargained with",
    "Captive children are freed or left",
    "The party understands the dream pastry trade and its victims"
  ],
  "connections": {
    "follows_from": ["story.arrival-in-barovia"],
    "leads_to": ["story.krezk-and-the-abbey"],
    "contrasts_with": [],
    "foreshadows": []
  },
  "emotional_arc": [
    { "scene": "scene.old-bonegrinder-approach", "beat": "The windmill on the hill looks like a landmark and turns out to be a trap — the party has been trained by the road to treat things at face value, and the Bonegrinder penalizes that habit" },
    { "scene": "scene.dream-pastry-trap", "beat": "The dream pastries work because the people eating them have nothing left to hope for in the waking world — the party confronts what it looks like when despair becomes a commodity and someone chooses to profit from it" },
    { "scene": "scene.morgantha-confrontation", "beat": "Morgantha is not frightened of the party; she has been here long enough to know that adventurers come and go, and that is its own kind of horror — the sense that she has outlasted everyone who ever tried to stop her" }
  ]
}
```

# Story: Old Bonegrinder

On the road between the village and Vallaki, a hag sells pastries from a cart. The pastries are called dream pastries, and the Barovians who eat them pay with their children's bones for the privilege of dreaming about somewhere else. Morgantha and her daughters have been running this operation for longer than anyone in Barovia can remember, and it persists because the people of Barovia have decided that a night of beautiful dreams is worth the price — or have stopped caring what the price is. The windmill is a place of genuine horror, filled with children being processed for ingredients and imprisoned for future use. The party's encounter with it is a tutorial in how Barovia profits from suffering in plain sight.

## Scenes

1. `scene.old-bonegrinder-approach` — The party reaches the windmill and realizes what kind of place it is
2. `scene.dream-pastry-trap` — The party encounters the dream pastry trade and its human cost
3. `scene.morgantha-confrontation` — The party faces Morgantha directly — defeat her, bargain with her, or be forced to leave

## What This Story Is About

The economics of despair. Morgantha's business model requires two things: misery and consent. The misery is provided by Strahd's rule; the consent is provided by people who have run out of alternatives. The dream pastry trade is not a symbol of evil — it is a system that functions because it fills a real need in a population that has been ground down far enough to accept its terms. The party cannot solve this by defeating Morgantha, because the need she fills exists independently of her. What they can do is disrupt the supply and free the children who are being consumed to meet it.

## Why It Matters

Old Bonegrinder is one of the few stories in the campaign where the party might leave without a clean resolution. Defeating Morgantha does not end the demand for dream pastries; it only ends this particular supplier. The story resists the pattern of clear victory that adventure narratives usually provide and forces the party to sit with a partial outcome. This is thematically appropriate for a campaign about a land that has been suffering for generations without resolution. The freed children also represent one of the few tangible rescues available in Barovia — small, insufficient, real.

## Connections

Follows from: `story.arrival-in-barovia` (the party encounters Morgantha's cart on the road)

Leads to: `story.krezk-and-the-abbey` (the western road continues past the Bonegrinder toward Krezk)
