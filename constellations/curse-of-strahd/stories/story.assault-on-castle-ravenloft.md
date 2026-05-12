```json
{
  "id": "story.assault-on-castle-ravenloft",
  "type": "story",
  "version": "1.0",
  "status": "draft",
  "owned_by": "curse-of-strahd",
  "tags": ["curse-of-strahd", "climax", "final-battle"],
  "story_type": "climax",
  "character": "character.returning-student",
  "scenes": [
    "scene.approaching-castle-ravenloft",
    "scene.entering-castle-ravenloft",
    "scene.navigating-the-castle",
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
  "connections": {
    "follows_from": ["story.collect-the-artifacts", "story.gather-the-allies"],
    "leads_to": [],
    "contrasts_with": [],
    "foreshadows": []
  }
}
```

# Story: Assault on Castle Ravenloft

The final confrontation. The party, armed with the artifacts and accompanied by their allies, ascends to Castle Ravenloft to face Strahd directly. This is the culmination of every choice made and every sacrifice given. The story's outcome is not predetermined—the party can triumph, fail, or find a path neither victory nor defeat.

## Scenes

1. `scene.approaching-castle-ravenloft` — The party journeys to the castle's gates
2. `scene.entering-castle-ravenloft` — The party breaches the castle's defenses
3. `scene.navigating-the-castle` — The party penetrates deeper into Strahd's domain
4. `scene.confronting-strahd` — The final confrontation with the vampire lord
5. `scene.strahd-defeated` — Victory—Strahd is destroyed and the curse broken
6. `scene.party-consumed-by-darkness` — Tragedy—Strahd triumphs and the party falls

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
