```json
{
  "id": "scene.ezmerelda-joins",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "primary_character": "character.adventuring-party",
  "location": "location.barovia-realm",
  "object": "object.expert-hunter",
  "scene_type": ["resolution", "happy-path"],
  "prominence": "moderate",
  "pass_threshold": 1.0,
  "preconditions": [
    {
      "source": "scene.convincing-van-richten",
      "outcome": "van-richten-allied"
    }
  ],
  "world_change": [
    {
      "id": "ezmerelda-allied",
      "description": "Ezmerelda d'Avenir, the Vistani monster hunter, has joined the party's cause"
    }
  ],
  "tags": [
    "curse-of-strahd",
    "allies",
    "ezmerelda"
  ],
  "expected_outcomes": [
    {
      "id": "scene.ezmerelda-joins/o1",
      "outcome": "Ezmerelda has joined the party alongside Van Richten"
    },
    {
      "id": "scene.ezmerelda-joins/o2",
      "outcome": "The party now has access to two experts in different but complementary skills"
    }
  ],
  "connections": {
    "follows_from": [
      "scene.convincing-van-richten"
    ],
    "leads_to": [
      "story.assault-on-castle-ravenloft"
    ],
    "rules_in_effect": []
  },
  "secondary_characters": [
    "character.rudolph-van-richten",
    "character.ezmerelda-davenir"
  ],
  "character_state": {
    "emotional": "trusting",
    "expectation": "The party expects Ezmerelda to be a bonus — another asset following Van Richten's lead",
    "fear": "That she will see through them where Van Richten's hope made him generous"
  },
  "character_state_after": {
    "emotional": "optimistic",
    "shift": "Ezmerelda's fearlessness is contagious — where Van Richten's decision was heavy with sacrifice, her joining feels like genuine belief that the party can win, and that belief is its own kind of armor"
  }
}
```

# Scene: Ezmerelda Joins

## Setup

After Van Richten has agreed to join the party, he introduces them to Ezmerelda d'Avenir, his longtime ally and fellow monster hunter. She is a Vistani woman with her own reasons for hating Strahd and her own expertise in navigating Barovia's dangers. Where Van Richten is methodical and technical, Ezmerelda is intuitive and fearless.

## The Interaction

Ezmerelda assesses the party quickly. She asks few questions and requires little convincing—if Van Richten trusts them, she is willing to join. She brings her own skills: she knows Vistani lore, she can move through Barovia's dangers with grace, and she carries her own magic and combat expertise. She is also less burdened by past failures than Van Richten; where he has learned caution, she maintains hope.

The meeting between Ezmerelda and the party may be brief or may develop into deeper dialogue. Either way, a new alliance is forged.

## Expected Outcomes

- **Severity: blocking** — Ezmerelda has joined the party alongside Van Richten
- **Severity: warning** — The party now has access to two experts in different but complementary skills

## When It Goes Wrong

Rarely does this scene go wrong if Van Richten has already joined. The primary risk is if Ezmerelda senses weakness or false hope in the party and decides they are not worth her time. She will say so directly and will leave.

## World Change

The party's growing army of allies is now significantly powerful. They have Van Richten's knowledge and Ezmerelda's intuition and skill. The party is no longer refugees or lone questers—they are a coalition of capable warriors and experts united against Strahd.

## Connections

Follows from: `scene.convincing-van-richten`

Leads to: `story.assault-on-castle-ravenloft` (with allies gathered, the final assault can be prepared)
