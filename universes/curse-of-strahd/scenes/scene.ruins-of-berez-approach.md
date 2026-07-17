```json
{
  "id": "scene.ruins-of-berez-approach",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "primary_character": "character.adventuring-party",
  "location": "location.ruins-of-berez",
  "object": "object.strahd-dominion",
  "scene_type": "threshold",
  "prominence": "moderate",
  "pass_threshold": 0.8,
  "preconditions": [
    "The party knows a stolen winery gem is held by a witch in the southern swamps"
  ],
  "world_change": [
    {
      "id": "berez-entered",
      "description": "The party is inside the flooded ruins of Berez and in Baba Lysaga's domain"
    }
  ],
  "secondary_characters": [],
  "character_state": {
    "emotional": "dread",
    "expectation": "Ruins mean abandoned; abandoned means empty; empty means manageable",
    "fear": "That the ruins are not abandoned; that the stillness of the floodwater is the stillness of something waiting"
  },
  "character_state_after": {
    "emotional": "exposed",
    "shift": "The party has crossed into the ruins and the feeling of being watched has not diminished \u2014 it has become a certainty; they are in someone's domain, and that someone knows it"
  },
  "expected_outcomes": [
    {
      "id": "scene.ruins-of-berez-approach/o1",
      "outcome": "The party is inside the ruins of Berez and has identified the elevated hut as Baba Lysaga's residence"
    },
    {
      "id": "scene.ruins-of-berez-approach/o2",
      "outcome": "The party understands that the scarecrows are not decorative and are watching them; stealth through this area is extremely difficult"
    },
    {
      "id": "scene.ruins-of-berez-approach/o3",
      "outcome": "Any party member who takes damage from the cold water or the creatures within it should be noted; the ruins are not just difficult terrain \u2014 they are an environment designed to weaken intruders before they reach the hut"
    }
  ],
  "connections": {
    "follows_from": [
      "scene.winery-quest-start"
    ],
    "leads_to": [
      "scene.baba-lysaga-confrontation"
    ],
    "contrasts_with": [],
    "rules_in_effect": [
      "rule.servants-of-strahd",
      "rule.darkness-eternal"
    ]
  },
  "tags": [
    "curse-of-strahd",
    "berez",
    "baba-lysaga",
    "threshold",
    "atmosphere",
    "horror"
  ]
}
```

# Scene: Entering the Ruins of Berez

## Setup

Berez was a village once. The river swallowed it when Strahd flooded the valley, punishment for a transgression that the land still carries. What remains is submerged: the tops of stone walls visible above black water, the outlines of streets legible in the mud, chimneys rising from the surface like gravestones for a settlement that drowned rather than burned. The smell is rot and standing water and something underneath that smell, older and more deliberate.

## The Interaction

The party enters Berez on foot, navigating the flooded streets. The water is knee-deep in the main thoroughfares and deeper in the spaces between the old house walls. It is cold and opaque. The party cannot see the bottom.

Moving through the ruins requires careful attention to the street layout — following the higher ground, avoiding the sudden drops where a floor has given way beneath the water. The sounds here are wrong: the drip of water from stonework, the occasional creak of something timber that has not fully surrendered to the flood yet, and a silence beneath all of it that is specific to a place where the natural sounds of wildlife have learned not to make noise.

The scarecrows appear as the party moves deeper in. They stand in the water on poles, dressed in old clothing, their stuffed heads turned to track movement. They are not alive in the conventional sense. But they move when the party is not looking directly at them, and their positions change between one observation and the next.

There is a hut visible in the distance, elevated above the waterline on a rise of ground near the river. Lights are visible in its windows. The hut is constructed in the way of something that could move if it chose to — its base is not quite settled, as though whatever it rests on is not permanently still.

The party has entered Baba Lysaga's domain. She knows. The scarecrows are her eyes.

## Expected Outcomes

- **Severity: blocking** — The party is inside the ruins of Berez and has identified the elevated hut as Baba Lysaga's residence
- **Severity: blocking** — The party understands that the scarecrows are not decorative and are watching them; stealth through this area is extremely difficult
- **Severity: warning** — Any party member who takes damage from the cold water or the creatures within it should be noted; the ruins are not just difficult terrain — they are an environment designed to weaken intruders before they reach the hut

## When It Goes Wrong

If the party triggers the scarecrows before reaching the hut, they will fight multiple animated constructs simultaneously while knee-deep in water that limits their movement. The scarecrows do not die easily and they have long reach. Fighting here benefits Baba Lysaga and costs the party resources they will need for the confrontation that follows.

If the party attempts to circle around the ruins to reach the hut from a different angle, they find that there is no angle from which the hut is not visible to the scarecrows — the creatures cover every approach.

## World Change

The party has crossed the threshold into Berez and is now committed. The ruins extend behind them as well as ahead, and retreating through them is as difficult as advancing. The confrontation with Baba Lysaga is now a matter of when, not whether.

## Connections

Follows from: `scene.winery-quest-start`

Leads to: `scene.baba-lysaga-confrontation`

Objects involved: `object.strahd-dominion` (Berez is part of Strahd's domain — a space he has shaped through catastrophe and left in the control of one of his most loyal servants)

Rules in effect: `rule.servants-of-strahd` (Baba Lysaga serves Strahd with a devotion that predates reason), `rule.darkness-eternal`
