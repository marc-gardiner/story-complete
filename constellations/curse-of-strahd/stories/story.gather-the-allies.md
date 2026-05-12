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
  }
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
