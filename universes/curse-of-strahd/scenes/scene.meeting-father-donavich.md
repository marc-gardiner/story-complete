```json
{
  "id": "scene.meeting-father-donavich",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "primary_character": "character.adventuring-party",
  "location": "location.village-of-barovia",
  "object": "object.village-settlement",
  "scene_type": "standard",
  "prominence": "moderate",
  "pass_threshold": 0.85,
  "preconditions": [
    "The party is in the village of Barovia"
  ],
  "world_change": [
    {
      "id": "donavich-met",
      "description": "The party knows of Doru and the failed vampire-hunting expedition that preceded them into Barovia"
    }
  ],
  "secondary_characters": [
    "character.father-donavich"
  ],
  "character_state": {
    "emotional": "curious",
    "expectation": "The party hopes the village priest might offer them guidance, shelter, or information about the land they have entered",
    "fear": "That the people of this village are so broken by what they live under that no useful help can be found here"
  },
  "character_state_after": {
    "emotional": "somber",
    "shift": "The party has seen what hope looks like when it has been hollowed out \u2014 Donavich is a man of faith who has lost his faith's ability to protect anyone he loves"
  },
  "expected_outcomes": [
    {
      "id": "scene.meeting-father-donavich/o1",
      "outcome": "The party learns about Doru's failed expedition to Castle Ravenloft and understands this as context for the current situation"
    },
    {
      "id": "scene.meeting-father-donavich/o2",
      "outcome": "The party learns that a vampire-in-progress is locked in the undercroft below the church"
    },
    {
      "id": "scene.meeting-father-donavich/o3",
      "outcome": "The party observes that Father Donavich's prayers no longer function \u2014 his holy symbols have no divine backing \u2014 which has implications for what the party might expect from their own divine magic in Barovia"
    }
  ],
  "connections": {
    "follows_from": [
      "scene.village-of-barovia-arrival"
    ],
    "leads_to": [
      "scene.doru-confrontation"
    ],
    "contrasts_with": [],
    "rules_in_effect": [
      "rule.servants-of-strahd"
    ]
  },
  "tags": [
    "curse-of-strahd",
    "village-of-barovia",
    "npc",
    "lore",
    "faith"
  ]
}
```

# Scene: Meeting Father Donavich

## Setup

The church at the edge of the village is the only building in the village of Barovia that shows signs of active, recent use — candles burning in the windows, fresh mud on the steps. Inside, Father Donavich kneels before the altar in the posture of prayer but in the attitude of exhaustion. He has been at this for a very long time. The church is cold and the holy symbols on the walls look like objects the god behind them has long since vacated. From beneath the floorboards — from the undercroft below — comes an intermittent sound: something moving. Something that sounds, at moments, almost like a young man calling for his father.

## The Interaction

Father Donavich does not startle when the party enters. He has stopped expecting anything from that direction. He rises, turns, and assesses them with the dull attention of someone who has been disappointed too many times to do more than note new arrivals. He offers what hospitality he can, which is not much.

He is willing to talk. In fact, once begun, he is difficult to stop. The isolation has accumulated. The sound from below punctuates everything.

He tells the party about his son Doru. Doru was a young man of optimistic faith — the kind of faith that believes goodness, properly applied, is a solution to everything. When a stranger arrived in the village some months ago and began speaking of a way to drive Strahd from his castle, Doru was first in line to volunteer. He organized a group from the village. They marched to Castle Ravenloft. Donavich prayed for them while they were gone. He prayed for days.

Only Doru came back. And what came back wearing Doru's face is not Doru.

Donavich explains this without drama, in the flat tone of a man reporting facts he has already processed past the point of feeling. The creature below is his son. It is also something Strahd sent back as a message. He cannot destroy it. He cannot save it. He keeps it alive — kept below, kept from hurting anyone — because he cannot bring himself to do otherwise, and because he cannot entirely give up the idea that somewhere inside the thing calling his name is the boy he raised.

He has not slept properly in months.

## Expected Outcomes

- **Severity: blocking** — The party learns about Doru's failed expedition to Castle Ravenloft and understands this as context for the current situation
- **Severity: blocking** — The party learns that a vampire-in-progress is locked in the undercroft below the church
- **Severity: warning** — The party observes that Father Donavich's prayers no longer function — his holy symbols have no divine backing — which has implications for what the party might expect from their own divine magic in Barovia

## When It Goes Wrong

If the party immediately demands to see or speaks dismissively of Doru, Donavich closes off entirely. He will answer no further questions and asks them to leave. The information he holds — including knowledge of the village, other NPCs, and the broader history of failed resistance to Strahd — becomes inaccessible unless the party repairs the relationship.

If the party asks Donavich to perform a blessing or healing and he attempts it and nothing happens, the moment of visible failure is one of the most demoralizing interactions available in the early game. Handle with care. The party needs to understand that divine support is compromised in Barovia, but this understanding should not break them before they have started.

## World Change

The party now knows that someone tried what they are attempting to try — and it went very badly. Doru's failed expedition is not just backstory. It is a data point: charging Castle Ravenloft without preparation is not heroism, it is a delivery service for Strahd's larder. The party has this information before they are likely to have made the same mistake.

## Connections

Follows from: `scene.village-of-barovia-arrival`

Leads to: `scene.doru-confrontation` (the party must decide what to do about the creature below)

Objects involved: `object.village-settlement` (the church is the social and spiritual center of the village)

Rules in effect: `rule.servants-of-strahd` (Doru's condition is a direct consequence of what Strahd does to those who challenge him)
