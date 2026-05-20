```json
{
  "id": "story.van-richten-unmasked",
  "type": "story",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "tags": ["curse-of-strahd", "vallaki", "van-richten"],
  "story_type": "core-journey",
  "character": "character.adventuring-party",
  "scenes": [
    "scene.rictavio-at-blue-water-inn",
    "scene.van-richten-identity-revealed",
    "scene.van-richten-knowledge-shared"
  ],
  "entry_conditions": [
    { "condition": "The party is in Vallaki and has reason to investigate the mysterious carnival master" }
  ],
  "world_effects": [
    "Van Richten is known to the party and no longer safely anonymous in Vallaki",
    "The party has an intelligence briefing on Strahd from Barovia's greatest expert"
  ],
  "connections": {
    "follows_from": ["story.vallaki-politics"],
    "leads_to": ["story.gather-the-allies"],
    "contrasts_with": [],
    "foreshadows": []
  },
  "emotional_arc": [
    { "scene": "scene.rictavio-at-blue-water-inn", "beat": "Rictavio performs eccentricity with the precision of a man who has been doing it long enough that the performance has started to feel like who he is — the party senses something wrong beneath the cheerfulness without being able to name it" },
    { "scene": "scene.van-richten-identity-revealed", "beat": "Van Richten drops the mask out of necessity rather than trust, and what the party gets is not warmth but professional candor — he tells them what he knows about Strahd because it is the most useful thing he can do, and usefulness is the only currency he still believes in" }
  ]
}
```

# Story: The Carnival Master Unmasked

The Blue Water Inn in Vallaki hosts a curious guest: Rictavio, a flamboyant carnival master with a covered wagon, a tiger, and a story that does not quite hold together under scrutiny. The party's investigation — or a chance encounter, or the Arabelle situation — eventually forces a confrontation with who Rictavio actually is. Rudolf van Richten, the most celebrated vampire hunter in the known world, has been living in Vallaki under a false identity, watching, waiting, and not fighting. His reveal is less triumphant than it should be. He is older than his reputation, more frightened than his legend, and the most knowledgeable person the party has met about the thing they are trying to kill.

## Scenes

1. `scene.rictavio-at-blue-water-inn` — The party encounters the mysterious Rictavio and begins pulling at the threads of his story
2. `scene.van-richten-identity-revealed` — The disguise falls away and the party meets the real Rudolf van Richten

## What This Story Is About

The gap between legend and person. Van Richten's reputation arrives in Barovia before he does — the party will have heard his name if they have done any research on Strahd at all. The story is about what happens when you meet your most useful ally and discover he is exhausted, compromised, and no longer fully committed to the mission that made him famous. He has not given up — he is still here, still watching — but the fire that forged his reputation is banked. The party must decide whether that makes him less useful or more human.

## Why It Matters

Van Richten is the party's intelligence asset. He knows more about Strahd's weaknesses, habits, and history than anyone they will meet. Getting him to share that knowledge, and eventually getting him to act rather than observe, is one of the major social challenges of the Vallaki arc. This story is the unlock — without it, the party approaches `story.gather-the-allies` without the information Van Richten carries. His knowledge of Barovia also contextualizes everything the party has already survived, reframing earlier events in a way that makes the danger feel more precise and less random.

## Connections

Follows from: `story.vallaki-politics` (the party must be resident in Vallaki)

Leads to: `story.gather-the-allies` (Van Richten must be unmasked before he can be recruited)
