```json
{
  "id": "scene.rictavio-at-blue-water-inn",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "primary_character": "character.adventuring-party",
  "location": "location.blue-water-inn",
  "object": "object.expert-hunter",
  "scene_type": ["threshold", "standard"],
  "prominence": "moderate",
  "pass_threshold": 0.85,
  "preconditions": [
    "The party has entered Vallaki and is staying at or visiting the Blue Water Inn"
  ],
  "world_change": [
    {
      "id": "rictavio-encountered",
      "description": "The party has met the man calling himself Rictavio and suspects he is a skilled hunter or specialist operating in disguise"
    }
  ],
  "secondary_characters": [
    "character.rudolph-van-richten"
  ],
  "character_state": {
    "emotional": "curious",
    "expectation": "The Blue Water Inn is where travelers and locals mix, and the party hopes to gather information in a less formal context than official meetings",
    "fear": "That everyone in Vallaki is being watched, including at the inn, and that open conversation is a liability"
  },
  "character_state_after": {
    "emotional": "intrigued",
    "shift": "Rictavio is clearly not who he says he is, and the question of who he actually is feels more important than any of the inn's other gossip"
  },
  "expected_outcomes": [
    {
      "id": "scene.rictavio-at-blue-water-inn/o1",
      "outcome": "The party meets the man calling himself Rictavio and identifies him as something other than a carnival master"
    },
    {
      "id": "scene.rictavio-at-blue-water-inn/o2",
      "outcome": "The party notes at least two specific inconsistencies in Rictavio's cover story"
    },
    {
      "id": "scene.rictavio-at-blue-water-inn/o3",
      "outcome": "The party does not blow Rictavio's cover in the inn's common room, which would have immediate and dangerous consequences for him"
    }
  ],
  "connections": {
    "follows_from": [
      "scene.vallaki-arrival"
    ],
    "leads_to": [
      "scene.van-richten-identity-revealed"
    ],
    "contrasts_with": [],
    "rules_in_effect": []
  },
  "tags": [
    "curse-of-strahd",
    "vallaki",
    "blue-water-inn",
    "van-richten",
    "disguise",
    "npc"
  ]
}
```

# Scene: Rictavio at the Blue Water Inn

## Setup

The Blue Water Inn is the most consistently inhabited building in Vallaki — not the safest, not the most official, but the one where the wine is reliable and the company is varied enough to be interesting. The Martikov family runs it with the focused competence of people who have been doing this a long time and have decided that the quality of their hospitality is the one thing in Barovia they can actually control. The common room in the evening has a fire, actual conversation, and the particular atmosphere of people who have chosen to spend their limited free time in proximity to other people rather than alone.

In the corner, nursing a cup of wine and reading from a small worn book, is a man whose carnival master's costume is slightly too theatrical to be genuine.

## The Interaction

The man who calls himself Rictavio is performing a specific version of himself: a traveling carnival impresario, slightly faded, cheerfully impractical, full of stories about exotic creatures and far-off cities. The performance is very good. It is also, to anyone paying attention, a performance.

The tells are small but numerous. His hands are not the hands of an entertainer — they are calloused in the specific patterns of someone who handles weapons regularly and has for a long time. When someone enters the inn behind him, his attention shifts without his head moving. His stories, while entertaining, contain precise geographical and practical details that suggest first-hand knowledge of places a carnival master would have passed through only briefly. He drinks slowly.

Rictavio engages with the party readily. He is charming, amusing, and genuinely good company. He asks questions about where they have come from with the casual interest of a storyteller collecting material. He offers nothing substantive about himself beyond the carnival master backstory.

However. If a party member directly demonstrates expertise in monster-hunting, mentions specific knowledge of vampiric or undead behavior, or shows familiarity with names associated with that world, Rictavio's performance shifts slightly. Not enough to be obvious, but enough — a pause, a recalibration, a slightly more direct quality to the questions he asks next.

He has a wagon somewhere outside Vallaki with something in it. He will mention this, just once, if the conversation warrants it — something about his performing animals. He does not press the point.

## Expected Outcomes

- **Severity: blocking** — The party meets the man calling himself Rictavio and identifies him as something other than a carnival master
- **Severity: blocking** — The party notes at least two specific inconsistencies in Rictavio's cover story
- **Severity: warning** — The party does not blow Rictavio's cover in the inn's common room, which would have immediate and dangerous consequences for him

## When It Goes Wrong

If the party publicly identifies Rictavio as a vampire hunter or calls out his disguise in the crowded inn, the situation deteriorates immediately. Vallaki's informants are present. The name Van Richten, if spoken, will reach the Baron by morning. Rictavio will be forced to abandon his lodgings and his wagon, and he will blame the party for it, which is fair.

If the party ignores Rictavio entirely, this scene can be deferred — but the Arabelle disappearance and the connection to Van Richten's Tower will eventually make him impossible to avoid. The meeting simply happens under less favorable circumstances.

## World Change

The party is now aware that a skilled, disguised expert is operating in Vallaki. They have a thread to pull. Whether they pull it carefully or impulsively will determine whether Van Richten becomes an asset or an enemy.

## Connections

Follows from: `scene.vallaki-arrival`

Leads to: `scene.van-richten-identity-revealed`

Objects involved: `object.expert-hunter` (the disguise is concealing exactly the kind of expertise the object represents)
