```json
{
  "id": "scene.amber-temple-escape",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "primary_character": "character.adventuring-party",
  "location": "location.amber-temple",
  "object": "object.amber-sarcophagus",
  "scene_type": ["resolution", "happy-path"],
  "prominence": "major",
  "pass_threshold": 0.85,
  "preconditions": [
    {
      "source": "scene.amber-sarcophagus-temptation",
      "outcome": "dark-gift-offered"
    }
  ],
  "world_change": [
    {
      "id": "amber-temple-complete",
      "description": "The party has left the Amber Temple; Kasimir's quest is resolved one way or another; the party's exposure to dark gifts is their legacy here"
    }
  ],
  "secondary_characters": [
    "character.kasimir-velikov"
  ],
  "character_state": {
    "emotional": "urgent",
    "expectation": "Getting out — the Temple has given them what it will give and taken what it will take; staying longer helps nothing",
    "fear": "That Kasimir's confrontation with Patrina's vestige will produce something they cannot contain; that leaving will be harder than entering was"
  },
  "character_state_after": {
    "emotional": "weary",
    "shift": "The party is out, which is what matters. What they carry out — in their hands and in their character sheets and in the changes written on whoever accepted a gift — is the permanent record of what the Temple cost them"
  },
  "expected_outcomes": [
    {
      "id": "scene.amber-temple-escape/o1",
      "outcome": "The party has exited the Amber Temple; Kasimir's quest is resolved in one of the possible states; condition.amber-temple-accessed is confirmed complete"
    },
    {
      "id": "scene.amber-temple-escape/o2",
      "outcome": "The party knows what they carry: any accepted dark gifts, any knowledge gained, any artifacts retrieved, and the specific outcome of Kasimir's attempt"
    },
    {
      "id": "scene.amber-temple-escape/o3",
      "outcome": "If any party member accepted a dark gift but has not yet fully understood its cost, that reckoning is coming during the journey back through Tsolenka Pass and in the weeks that follow"
    }
  ],
  "connections": {
    "follows_from": [
      "scene.amber-sarcophagus-temptation"
    ],
    "leads_to": [],
    "contrasts_with": [],
    "rules_in_effect": [
      "rule.dark-powers-corruption",
      "rule.darkness-eternal"
    ]
  },
  "tags": ["curse-of-strahd", "amber-temple", "kasimir", "resolution", "escape", "dark-vestiges"]
}
```

# Scene: Leaving the Amber Temple

## Setup

The Temple's deeper chambers have been navigated. The vestiges have been encountered, in some cases engaged, in some cases bargained with. Kasimir has reached the chamber he came for — the sarcophagus that holds what remains of Patrina's consciousness, the vestige that formed from his sister's dark knowledge after her death. What happens when he stands before it determines what the party carries out through the entrance.

## The Interaction

Kasimir's confrontation with Patrina's vestige is not something the party can fully participate in. It is a conversation between a brother and what remains of his sister after centuries in amber, and the language it operates in is private. The party can observe from the threshold of the chamber. They can intervene if what they see requires it. They cannot make the choice for him.

The possible outcomes span a range. In the best case, Kasimir performs the resurrection ritual, and Patrina returns — changed, dark-gifted, carrying the full burden of what she sought here originally, but present. In the worst case, the vestige's offer requires a cost Kasimir will not pay, and he leaves with nothing but the knowledge that his grief was not sufficient currency for what he wanted. In a third case, Kasimir accepts the vestige's terms and the resurrection succeeds but Patrina is not what he expected — the centuries have not preserved her, only her echo.

Whatever the outcome of that confrontation, the Temple is still the Temple, and the party needs to leave.

The exit requires passing back through the halls they entered through, navigating past the constructs that have been alerted, and recovering anyone who wandered or was detained during the party's time inside. The journey out is shorter than the journey in, because they are not stopping to examine anything — they are moving with the specific efficiency of people who understand that the longer they stay, the more the Temple will find to offer them.

The constructs guard the interior, not the exit. Leaving is permitted. The vestiges do not prevent departure; they simply note it.

At the threshold, the mist of Tsolenka Pass hits the party like a reminder that the world outside the Temple exists and is cold and is, comparatively, clean.

## Expected Outcomes

- **Severity: blocking** — The party has exited the Amber Temple; Kasimir's quest is resolved in one of the possible states; condition.amber-temple-accessed is confirmed complete
- **Severity: blocking** — The party knows what they carry: any accepted dark gifts, any knowledge gained, any artifacts retrieved, and the specific outcome of Kasimir's attempt
- **Severity: warning** — If any party member accepted a dark gift but has not yet fully understood its cost, that reckoning is coming during the journey back through Tsolenka Pass and in the weeks that follow

## When It Goes Wrong

If the party is still fighting constructs deep in the Temple when the time comes to leave, the exit route may be cut off. There are secondary exits — the Temple was built for access as well as containment — but finding them requires knowledge the party may not have.

If Kasimir's confrontation with Patrina's vestige went badly — if he attempted the resurrection and it failed catastrophically, or if the resurrected Patrina is immediately dangerous — the party is leaving the Temple with a new problem that they brought with them from inside.

If a party member who accepted a dark gift is beginning to manifest its cost during the exit — if the behavioral change is already visible, if the physical transformation has begun — the party's ability to move efficiently is complicated by the need to manage that person's condition.

## World Change

The Amber Temple chapter is closed. Whatever happened here — accepted gifts, refused gifts, Kasimir's success or failure, knowledge gained or lost — is now fixed. The Temple will remain as it is. The vestiges will wait for the next visitor. The party leaves with the permanent record of their choices, and that record will inform everything that follows.

## Connections

Follows from: `scene.amber-sarcophagus-temptation`

Objects involved: `object.amber-sarcophagus` (the last sight of the Temple — the sarcophagi receding behind the party as they walk toward the entrance)

Rules in effect: `rule.dark-powers-corruption` (what the Temple gave, it keeps a claim on — the dark gifts do not expire when the party leaves the building), `rule.darkness-eternal`
