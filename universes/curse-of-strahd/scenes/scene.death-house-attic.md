```json
{
  "id": "scene.death-house-attic",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "primary_character": "character.adventuring-party",
  "location": "location.death-house",
  "object": "object.death-house-haunting",
  "scene_type": "standard",
  "prominence": "major",
  "pass_threshold": 0.85,
  "preconditions": [
    {
      "source": "scene.death-house-entry",
      "outcome": "death-house-entered"
    }
  ],
  "world_change": [
    {
      "id": "durst-secret-uncovered",
      "description": "The party learns that Death House belongs to a cult that sacrificed children and innocents to dark powers in Strahd's name"
    }
  ],
  "secondary_characters": [
    "character.rose-and-thorn"
  ],
  "character_state": {
    "emotional": "dread",
    "expectation": "The party expects to find the children's parents, perhaps disturbed or mad, and to deal with whatever creature lurks below",
    "fear": "That the full truth of this house will be more terrible than a simple monster"
  },
  "character_state_after": {
    "emotional": "horror",
    "shift": "The party has discovered that the children were murdered by their own parents as cult offerings, and that they have been guided through this house by the ghosts of those children ever since"
  },
  "expected_outcomes": [
    {
      "id": "scene.death-house-attic/o1",
      "outcome": "The party discovers documentary evidence of the Durst family's cult activities and the nature of the ritual chamber below"
    },
    {
      "id": "scene.death-house-attic/o2",
      "outcome": "Rose and Thorn are confirmed as ghosts; their deaths were not accidental but were deliberate acts by their parents"
    },
    {
      "id": "scene.death-house-attic/o3",
      "outcome": "The party understands that the basement ritual demands a sacrifice \u2014 and they are now inside the house where that ritual must be completed or refused"
    }
  ],
  "connections": {
    "follows_from": [
      "scene.death-house-entry"
    ],
    "leads_to": [
      "scene.death-house-escape"
    ],
    "contrasts_with": [],
    "rules_in_effect": [
      "rule.eternal-curse",
      "rule.dark-powers-corruption"
    ]
  },
  "tags": ["curse-of-strahd", "death-house", "revelation", "horror", "cult"]
}
```

# Scene: Death House — The Attic Nursery

## Setup

The upper floors of the house tell a story in objects: a nursery with two small beds that have not been slept in for what looks like years, a locked room with cult regalia hidden beneath a false bottom in the wardrobe, a master bedroom where the air is so cold that breath mists. Documents scattered through the upper rooms — letters, a journal, a ledger — describe a husband and wife who believed that paying tribute to the master of the land would bring them fortune and protection. The tribute was their servants, then their neighbors, then, at the end, their children.

## The Interaction

At some point during the exploration of the upper floors, Rose and Thorn become impossible to ignore as ghosts. Their reflections do not appear in mirrors. One of them passes through a closed door without opening it. When the party confronts this directly, the children do not deny it.

Rose explains what she remembers: waking up in the attic, cold and hungry, calling for their parents, no one coming. She does not fully understand what happened. She knows the monster in the basement is connected to their parents somehow. She knows she and Thorn cannot leave the house. She has been waiting in the attic for a very long time for someone to come who might be able to fix things.

The nursery contains a hidden compartment with a letter that makes the cult's practices explicit. The letter is addressed to the Durst family patriarch from a figure associated with dark powers beneath the house. It speaks of the family's dedicated service, of the offerings made in the ritual chamber below, and of the children specifically — described not as victims but as the "most perfect" of offerings.

If the party shares this with Rose, she becomes very still. She already knew, in the way that ghosts know things they could not have known in life. She simply could not say it aloud until someone else said it first.

## Expected Outcomes

- **Severity: blocking** — The party discovers documentary evidence of the Durst family's cult activities and the nature of the ritual chamber below
- **Severity: blocking** — Rose and Thorn are confirmed as ghosts; their deaths were not accidental but were deliberate acts by their parents
- **Severity: warning** — The party understands that the basement ritual demands a sacrifice — and they are now inside the house where that ritual must be completed or refused

## When It Goes Wrong

If the party dismisses the documents without reading them, they will descend to the basement without understanding what the ritual chamber will demand of them. They will face the choice of completing the sacrifice without context, making a blind moral decision under pressure.

If a party member attempts to possess one of the ghost children or uses magic to extract more information than the children can give, Rose retreats and refuses further contact. Thorn simply watches from the corner of the room, silent, with that patient expression. The party loses an ally for the remaining time in the house.

If the party destroys the children's remains in the attic (small hidden bones beneath the floorboards), the ghosts are released — but this also removes the only guides who know the safe paths through the house. The party will need to navigate the remaining floors and basement without assistance.

## World Change

The party now understands the pattern that Barovia enforces: the dark powers extract a price, and those who deal with them do not always understand what they are selling until it is gone. The Durst family believed they were trading strangers for safety. They ended by trading their children. This is Barovia's operating principle made visible in miniature, and the party has seen it with their own eyes before they have spent a single night in the land.

## Connections

Follows from: `scene.death-house-entry`

Leads to: `scene.death-house-escape` (the party must descend to the basement and face the ritual chamber before the house releases them)

Objects involved: `object.curse-boundary` (the house's boundaries are maintained by the same dark powers the cult served)

Rules in effect: `rule.eternal-curse`, `rule.dark-powers-corruption`
