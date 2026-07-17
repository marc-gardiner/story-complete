```json
{
  "id": "scene.morgantha-confrontation",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "primary_character": "character.adventuring-party",
  "location": "location.old-bonegrinder",
  "object": "object.dream-pastries",
  "scene_type": ["resolution", "happy-path"],
  "prominence": "major",
  "pass_threshold": 0.85,
  "preconditions": [
    {
      "source": "scene.dream-pastry-trap",
      "outcome": "dream-pastry-consumed"
    }
  ],
  "world_change": [
    {
      "id": "bonegrinder-resolved",
      "description": "Morgantha is defeated or bargained with; captive children are freed or left; the dream pastry operation ends or continues"
    }
  ],
  "secondary_characters": [
    "character.morgantha"
  ],
  "character_state": {
    "emotional": "resolute",
    "expectation": "A fight, or at least a direct confrontation — the party is done with subtlety",
    "fear": "That Morgantha is more powerful than them, that the children are being used as leverage, and that winning here will cost more than they can afford"
  },
  "character_state_after": {
    "emotional": "exhausted",
    "shift": "The confrontation is over, but the windmill has left a residue — whatever the outcome, the party has seen what Barovia does to the innocent when no one intervenes, and they carry that forward"
  },
  "expected_outcomes": [
    {
      "id": "scene.morgantha-confrontation/o1",
      "outcome": "The dream pastry effect on the afflicted party member or NPC has been resolved — either through combat victory, bargaining, or recovery of the hag's heartstone"
    },
    {
      "id": "scene.morgantha-confrontation/o2",
      "outcome": "The party knows the children are (or were) held in the upper room and has made a decision about them"
    },
    {
      "id": "scene.morgantha-confrontation/o3",
      "outcome": "If the party bargained with Morgantha and left the children, any subsequent interaction with the Barovian villages will be coloured by the knowledge of what they chose — whether or not anyone else knows"
    }
  ],
  "connections": {
    "follows_from": [
      "scene.dream-pastry-trap"
    ],
    "leads_to": [],
    "contrasts_with": [],
    "rules_in_effect": [
      "rule.dark-powers-corruption",
      "rule.darkness-eternal",
      "rule.servants-of-strahd"
    ]
  },
  "tags": ["curse-of-strahd", "old-bonegrinder", "morgantha", "resolution", "combat", "children"]
}
```

# Scene: Inside the Old Bonegrinder

## Setup

The windmill's interior smells of rendered fat and something else — something that used to be human. The ground floor holds the grinding equipment, old and enormous, and the smell is strongest here. The stairs lead up. From above comes a sound that might be crying, distant and muffled, or might be the wind in the sails.

Morgantha is waiting. She knew they were coming from the moment the first party member set foot on the path to the door. She has had time to prepare, and she has spent that time doing it.

## The Interaction

Morgantha in her lair is not the warm grandmother from the road. She is larger in some way that is difficult to quantify — more present, more certain of her ground. She sits near the grinding wheel and she watches the party enter with the patience of something that has waited out harder visitors than these.

She offers them a deal before the first blow is struck. She is pragmatic in the way of creatures who have survived by knowing when to trade. She has information — she knows things about Barovia's dark corners that the party cannot find elsewhere. She knows where certain people are, certain items move, certain deals can be made. If the party leaves her operation intact and takes their afflicted companion and goes, she will cure the pastry effect and throw in a piece of information as a goodwill gesture.

The children locked in the upper room are part of the negotiation. She uses them as leverage without quite saying so. She calls them guests.

If the party chooses to fight, Morgantha is a genuine threat — a night hag in her lair with environmental advantages and no reason to hold back. The children are in danger during the fight; the upper room is not safe if things go wrong downstairs. The party can win, but not easily, and not without making decisions about acceptable risk to non-combatants.

If the party bargains with her and takes the deal, they leave with their companion and a piece of intelligence, and the children remain. That choice will follow them.

## Expected Outcomes

- **Severity: blocking** — The dream pastry effect on the afflicted party member or NPC has been resolved — either through combat victory, bargaining, or recovery of the hag's heartstone
- **Severity: blocking** — The party knows the children are (or were) held in the upper room and has made a decision about them
- **Severity: warning** — If the party bargained with Morgantha and left the children, any subsequent interaction with the Barovian villages will be coloured by the knowledge of what they chose — whether or not anyone else knows

## When It Goes Wrong

If the party kills Morgantha but fails to fully neutralize her coven connection — her fellow hags who are elsewhere in Barovia — she may reform at a later point, with a long memory. Night hags do not die cleanly when their coven remains intact.

If the party attempts to take the heartstone without either killing Morgantha or securing a deal, the resulting fight happens immediately, on her terms, with the heartstone out of reach. This is the worst possible version of the encounter.

## World Change

The Old Bonegrinder is resolved. The dream pastry operation ends, continues under hag management, or is interrupted depending on the outcome. The captive children's fate is set. The party has a permanent data point about what Barovia asks of people who pass through it — and what it costs to answer that call versus the cost of walking away.

## Connections

Follows from: `scene.dream-pastry-trap`

Objects involved: `object.dream-pastries` (the reason for the confrontation and the instrument of Morgantha's trade)

Rules in effect: `rule.dark-powers-corruption`, `rule.darkness-eternal`, `rule.servants-of-strahd` (Morgantha operates within Strahd's domain and is, in a loose sense, part of the apparatus of his land)
