```json
{
  "id": "scene.meeting-ireena-and-ismark",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "primary_character": "character.adventuring-party",
  "location": "location.village-of-barovia",
  "object": "object.village-settlement",
  "scene_type": "standard",
  "prominence": "major",
  "pass_threshold": 1.0,
  "preconditions": [
    {
      "source": "scene.village-of-barovia-arrival",
      "outcome": "village-reached"
    }
  ],
  "world_change": [
    {
      "id": "ireena-met",
      "description": "The party has met Ireena Kolyana and knows of Strahd's obsession with her"
    },
    {
      "id": "ismark-met",
      "description": "The party has met Ismark Kolyanovich and learned of his desperate attempt to protect his sister"
    },
    {
      "id": "party-sworn-to-protect-ireena",
      "description": "The party has implicitly (or explicitly) accepted the burden of protecting Ireena from Strahd"
    }
  ],
  "tags": [
    "curse-of-strahd",
    "arrival",
    "alliance"
  ],
  "expected_outcomes": [
    {
      "id": "scene.meeting-ireena-and-ismark/o1",
      "outcome": "The party understands that Strahd is not a distant threat but an immediate danger"
    },
    {
      "id": "scene.meeting-ireena-and-ismark/o2",
      "outcome": "The party has met Ireena Kolyana and now has personal stakes in the conflict"
    },
    {
      "id": "scene.meeting-ireena-and-ismark/o3",
      "outcome": "The party begins to understand the burden they are taking on if they pledge to help Ireena"
    }
  ],
  "connections": {
    "follows_from": [
      "scene.village-of-barovia-arrival"
    ],
    "leads_to": [
      "scene.strahd-first-invitation"
    ],
    "rules_in_effect": [
      "rule.eternal-curse",
      "rule.servants-of-strahd"
    ]
  },
  "secondary_characters": [
    "character.ireena-kolyana",
    "character.ismark-kolyanovich"
  ],
  "character_state": {
    "emotional": "helpless",
    "expectation": "The party expects to be observers in this village — strangers in a strange land, not yet responsible for anyone's fate",
    "fear": "That responsibility for real people's suffering is about to be placed on their shoulders before they understand the rules of this world"
  },
  "character_state_after": {
    "emotional": "compassionate",
    "shift": "Ireena's situation has made the danger personal and human — the party now carries the weight of knowing there is a specific person who will be harmed if they fail"
  }
}
```

# Scene: Meeting Ireena and Ismark

## Setup

At The Blood of the Vine tavern or elsewhere in the village, a young woman with striking features and a determined expression approaches the party cautiously. She introduces herself as Ireena Kolyana. With her is a younger man—her brother Ismark—who carries the exhaustion of someone who has been fighting a losing battle for a very long time. Ireena is direct: she has heard that the party are adventurers, people from outside Barovia. She needs help.

## The Interaction

Ireena explains, with brutal honesty, that Strahd von Zarovich—the vampire who rules Barovia—has become obsessed with her. He has come to her home multiple times. He claims she is the reincarnation of a woman named Tatyana, someone he loved centuries ago. He wants her. He will not be denied. Ismark has tried to protect her, but protection is impossible against someone with Strahd's power. Their father is dead—likely killed by Strahd's servants. Ireena wants to flee, but she knows escape is impossible (the Svalich Woods, the eternal curse). So she proposes: help her hide, or help her become strong enough to fight back, or help her find sanctuary.

The emotional weight of this is significant. Ireena is not naive or helpless, but she is human and she is afraid. Ismark's desperation is palpable.

## Expected Outcomes

- **Severity: blocking** — The party understands that Strahd is not a distant threat but an immediate danger
- **Severity: blocking** — The party has met Ireena Kolyana and now has personal stakes in the conflict
- **Severity: warning** — The party begins to understand the burden they are taking on if they pledge to help Ireena

## When It Goes Wrong

If the party refuses to help or shows indifference, Ireena will be deeply hurt but accepting—she is used to disappointment. If the party agrees to help and then abandons Ireena later, the emotional impact is significant and may haunt them. If the party treats Ireena as a damsel to be rescued rather than as an agent in her own story, she will push back, asserting her own agency and intelligence.

## World Change

The party has met Ireena. Whether they have sworn to protect her or not, the meeting has happened and they now have a face to put to the obsession driving Strahd. They also now understand that there are people in Barovia worth saving—that this is not just a quest for treasure but a struggle for the freedom and safety of real people.

The weight of the curse now feels personal.

## Connections

Follows from: `scene.village-of-barovia-arrival`

Leads to: `scene.strahd-first-invitation` (Strahd learns of the party and makes contact)

Rules in effect: `rule.eternal-curse`, `rule.servants-of-strahd`
