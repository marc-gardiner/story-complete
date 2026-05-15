```json
{
  "id": "story.gather-the-allies",
  "type": "story",
  "version": "1.0",
  "status": "draft",
  "owned_by": "curse-of-strahd",
  "tags": ["curse-of-strahd", "alliance", "allies"],
  "story_type": "alliance-building",
  "character": "character.adventuring-party",
  "scenes": [
    "scene.searching-for-van-richten",
    "scene.van-richten-first-contact",
    "scene.convincing-van-richten",
    "scene.ezmerelda-joins"
  ],
  "entry_conditions": [
    { "source": "scene.tarokka-reading", "outcome": "key-ally-identified" }
  ],
  "world_effects": [
    "van-richten-allied: The expert monster hunter has joined the party",
    "ezmerelda-allied: The Vistani hunter has joined the party (if applicable)",
    "The party now has powerful allies who know Strahd's weaknesses and strategies"
  ],
  "connections": {
    "follows_from": ["story.tarokka-reading"],
    "leads_to": ["story.assault-on-castle-ravenloft"],
    "contrasts_with": [],
    "foreshadows": []
  },
  "emotional_arc": [
    { "scene": "scene.searching-for-van-richten", "beat": "The search tests whether the party's commitment is real — weeks of dead ends and closed doors force them to prove they want this enough to keep trying when they have no evidence it will work" },
    { "scene": "scene.van-richten-first-contact", "beat": "Finding Van Richten reveals the cost of this war's history — he does not greet them as saviours but as more people who might get him killed, and the party must sit with that" },
    { "scene": "scene.convincing-van-richten", "beat": "Van Richten's agreement is not relief — it is the party inheriting the weight of his past failures and his grief, and the responsibility of not wasting the last hope he has left" },
    { "scene": "scene.ezmerelda-joins", "beat": "Ezmerelda's arrival introduces something the party has not felt since entering Barovia: genuine, unqualified belief that they can succeed — her fearlessness changes the emotional texture of the coalition" }
  ]
}
```

# Story: Gather the Allies

The party seeks out the NPCs identified by the Tarokka reading, particularly the expert monster hunter who has dedicated his life to defeating Strahd. This story is about building a coalition and gaining the knowledge that only those who have studied Strahd can provide.

## Scenes

1. `scene.searching-for-van-richten` — The party hunts for the legendary vampire hunter
2. `scene.van-richten-first-contact` — The party finds Van Richten, wary and disguised
3. `scene.convincing-van-richten` — The party must convince him that this time, they can succeed
4. `scene.ezmerelda-joins` — Van Richten's associate joins the party

## What This Story Is About

Trust and expertise. The party must convince seasoned hunters to believe in them. Van Richten has failed before and carries the weight of those failures. The story is about overcoming his skepticism and earning his alliance through demonstrated capability or force of character.

## Why It Matters

The allies gathered here are force multipliers. They provide tactical knowledge, combat skill, and morale. More importantly, they represent the hope that Strahd can be defeated—people who have already dedicated decades to this fight believe it is possible.

## Connections

Follows from: `story.tarokka-reading` (the reading identifies the key ally)

Leads to: `story.assault-on-castle-ravenloft` (the party now has allies to bring into the final fight)
