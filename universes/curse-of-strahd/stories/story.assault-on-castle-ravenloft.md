```json
{
  "id": "story.assault-on-castle-ravenloft",
  "type": "story",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "tags": ["curse-of-strahd", "climax", "final-battle"],
  "story_type": "adversarial",
  "character": "character.adventuring-party",
  "scenes": [
    "scene.approaching-castle-ravenloft",
    "scene.entering-castle-ravenloft",
    "scene.navigating-the-castle",
    "scene.heart-of-sorrow-confrontation",
    "scene.confronting-strahd",
    "scene.strahd-defeated",
    "scene.party-consumed-by-darkness",
    "scene.strahd-redeemed"
  ],
  "entry_conditions": [
    { "source": "scene.artifacts-assembled", "outcome": "all-artifacts-held" },
    { "condition": "The party is ready to face Strahd and end the curse" }
  ],
  "world_effects": [
    "strahd-destroyed: Strahd von Zarovich has been defeated and destroyed",
    "curse-broken: The curse binding Barovia and Strahd is shattered",
    "barovia-freed: Barovia and its people are released from Strahd's dominion"
  ],
  "decision_log": [
    "SPIDR soft signal, P and R (2026-11-07, SPIDR gate spec 2.0): kept as one story. The forks are the campaign's finale: at the gate (enter, or attack too early) and at the end (Strahd defeated, the party consumed, Strahd redeemed). In a game campaign the branching endings are the content, and they share one approach through the castle, so splitting by path would cut one finale into four. R: approaching the castle runs several of Barovia's rules at once by design.",
    "follows_from story.collect-the-artifacts and story.gather-the-allies: a state dependency, not a sequencing preference. The assault needs every artifact in hand (entry condition: scene.artifacts-assembled outcome all-artifacts-held) and the party ready to face Strahd."
  ],
  "connections": {
    "follows_from": ["story.collect-the-artifacts", "story.gather-the-allies"],
    "leads_to": [],
    "contrasts_with": [],
    "foreshadows": []
  },
  "emotional_arc": [
    { "scene": "scene.approaching-castle-ravenloft", "beat": "The castle does not need to speak — its presence on the cliff communicates that everything the party has prepared for is about to be weighed against what Strahd has spent centuries becoming" },
    { "scene": "scene.entering-castle-ravenloft", "beat": "The open gates reveal Strahd's confidence — the party has not broken into his home, they have been admitted, and the distinction strips away the agency they thought they carried" },
    { "scene": "scene.navigating-the-castle", "beat": "The castle's malice is personal — shifting corridors and living architecture confirm that Strahd is not waiting for them, he is playing with them, and surviving the maze is the first test of whether they can outlast his contempt" },
    { "scene": "scene.heart-of-sorrow-confrontation", "beat": "Reaching the Heart of Sorrow is the moment the party understands the architecture of Strahd's invulnerability — they have not been failing, they have been absorbed, and destroying the Heart is proof that the castle can be dismantled if you know where to cut" },
    { "scene": "scene.confronting-strahd", "beat": "Standing before Strahd, the party confronts the gap between everything they believe they have become and what defeating a centuries-old vampire lord actually requires — the outcome is uncertain and the uncertainty is the point" },
    { "scene": "scene.strahd-defeated", "beat": "Victory feels like exhaling — the party does not celebrate but absorbs the silence of a curse lifting, understanding that the cost of this moment runs backward through every choice, every loss, every person they could not save" },
    { "scene": "scene.party-consumed-by-darkness", "beat": "The tragedy ending does not feel like failure in the moment — it feels like running out of options one by one until the last one is gone, and what remains for Barovia is the knowledge that even the best they had was not enough" },
    { "scene": "scene.strahd-redeemed", "beat": "The redemption ending leaves the party holding a sorrow without a name — they came to destroy a monster and instead witnessed something they cannot fully understand, the remnant of a man who remembered love too late to be saved by it" }
  ]
}
```

# Story: Assault on Castle Ravenloft

The final confrontation. The party, armed with the artifacts and accompanied by their allies, ascends to Castle Ravenloft to face Strahd directly. This is the culmination of every choice made and every sacrifice given. The story's outcome is not predetermined—the party can triumph, fail, or find a path neither victory nor defeat.

## Scenes

1. `scene.approaching-castle-ravenloft` — The party journeys to the castle's gates
2. `scene.entering-castle-ravenloft` — The party breaches the castle's defenses
3. `scene.navigating-the-castle` — The party penetrates deeper into Strahd's domain
4. `scene.heart-of-sorrow-confrontation` — The party climbs to the castle's highest spire and destroys the Heart of Sorrow
5. `scene.confronting-strahd` — The final confrontation with the vampire lord
6. `scene.strahd-defeated` — Victory—Strahd is destroyed and the curse broken
7. `scene.party-consumed-by-darkness` — Tragedy—Strahd triumphs and the party falls

*(Redemption ending via `scene.strahd-redeemed` if Ireena's path is taken)*

## What This Story Is About

Reckoning. Everything the party has learned, gathered, and become is tested. The story asks: Can you overcome despair? Can you trust your allies? Can you be the heroes this world needs you to be?

## Why It Matters

This is the end of the beginning. Win or lose, Strahd's reign over Barovia cannot continue—either because he is defeated, or because the party falls and Barovia passes under new darkness. The world is transformed by this story's outcome.

## Connections

Follows from: `story.collect-the-artifacts` and `story.gather-the-allies` (the party must be ready)

Preconditions: The party must hold all three artifacts. They cannot proceed without them.

## Multiple Endings

This story branches into three possible terminal states:
- **Victory** (`scene.strahd-defeated`) — The party succeeds, Strahd is destroyed, the curse is broken
- **Tragedy** (`scene.party-consumed-by-darkness`) — The party falls, Strahd remains supreme, despair reigns
- **Redemption** (`scene.strahd-redeemed`) — Ireena's love (or sacrifice) redeems Strahd, the curse transforms but does not break entirely
