```json
{
  "id": "scene.strahd-first-invitation",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "primary_character": "character.adventuring-party",
  "location": "location.village-of-barovia",
  "object": "object.strahd-invitation",
  "scene_type": "standard",
  "prominence": "major",
  "pass_threshold": 1.0,
  "preconditions": [
    {
      "source": "scene.meeting-ireena-and-ismark",
      "outcome": "ireena-met"
    }
  ],
  "world_change": [
    {
      "id": "strahd-aware-of-party",
      "description": "Strahd von Zarovich is now aware of the party's arrival and has claimed interest in them"
    },
    {
      "id": "strahd-invitation-extended",
      "description": "Strahd has formally invited the party to Castle Ravenloft"
    }
  ],
  "tags": [
    "curse-of-strahd",
    "arrival",
    "strahd-encounter"
  ],
  "expected_outcomes": [
    {
      "id": "scene.strahd-first-invitation/o1",
      "outcome": "The party realizes they are not hidden or safe. Strahd sees all in Barovia."
    },
    {
      "id": "scene.strahd-first-invitation/o2",
      "outcome": "The party understands that Strahd is aware of them and has claimed them as \"guests\" in his domain"
    },
    {
      "id": "scene.strahd-first-invitation/o3",
      "outcome": "The party feels the direct attention of a vampire lord and begins to understand the weight of Strahd's power"
    }
  ],
  "connections": {
    "follows_from": [
      "scene.meeting-ireena-and-ismark"
    ],
    "leads_to": [
      "scene.departure-to-vallaki"
    ],
    "rules_in_effect": [
      "rule.strahd-dominion",
      "rule.servants-of-strahd"
    ]
  },
  "secondary_characters": [
    "character.strahd-von-zarovich"
  ],
  "character_state": {
    "emotional": "nervous",
    "expectation": "The party expected to operate unnoticed for a while longer \u2014 to gather information before the danger noticed them",
    "fear": "That they are already known, already claimed, and that the game they have been thrust into has rules they do not understand"
  },
  "character_state_after": {
    "emotional": "threatened",
    "shift": "The party understands for the first time that Strahd views them as pieces on his board \u2014 the invitation is not hospitality, it is ownership, and refusing it changes nothing"
  }
}
```

# Scene: Strahd's First Invitation

## Setup

That night, a black carriage arrives at the village. Figures emerge from the mist—servants of Strahd, pale and silent. They search for the party. When they find them, they deliver a message written in an elegant script on blood-red parchment. The message is an invitation from Count Strahd von Zarovich. He welcomes the party to his domain. He has heard of their arrival. He would be honored if they would visit him at Castle Ravenloft, his home. The invitation is polite, courteous, and absolutely a threat.

## The Interaction

The servants are courteous but emotionless. They answer questions with formal courtesy: Yes, the count is serious. Yes, the party is expected. No, the party should not keep the count waiting. The servants remain until morning, then depart whether the party has responded or not. The message they have delivered is clear: Strahd knows the party is here. He is watching. He has claimed an interest in them.

The villagers witness this and their fear deepens. No one speaks the truth aloud, but it is understood: Strahd does not send polite invitations to people he intends to ignore. He is testing the party, toying with them.

## Expected Outcomes

- **Severity: blocking** — The party realizes they are not hidden or safe. Strahd sees all in Barovia.
- **Severity: blocking** — The party understands that Strahd is aware of them and has claimed them as "guests" in his domain
- **Severity: warning** — The party feels the direct attention of a vampire lord and begins to understand the weight of Strahd's power

## When It Goes Wrong

If the party attempts to harm the servants or refuses the invitation disrespectfully, Strahd's next move will be more direct and more violent. He will come himself, or he will take Ireena, or he will destroy something the party cares about. Strahd tolerates defiance poorly.

If the party accepts the invitation immediately and travels to Castle Ravenloft without further preparation, they will likely walk into a trap designed to entertain and humble them.

## World Change

Strahd has acknowledged the party's existence. This is significant—in Barovia, to be noticed by Strahd is both an honor and a curse. The party now has a direct connection to him. Every subsequent action will be known to him, at least eventually. The party cannot hide in Barovia. They can only choose how to respond to Strahd's attention.

Strahd is no longer a distant threat. He is immediate and personal.

## Connections

Follows from: `scene.meeting-ireena-and-ismark`

Leads to: `scene.departure-to-vallaki` (the party chooses how to respond to the invitation)

Rules in effect: `rule.strahd-dominion`, `rule.servants-of-strahd`
