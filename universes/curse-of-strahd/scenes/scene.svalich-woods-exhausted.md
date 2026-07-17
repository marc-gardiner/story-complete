```json
{
  "id": "scene.svalich-woods-exhausted",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "primary_character": "character.adventuring-party",
  "location": "location.svalich-woods",
  "object": "object.barovia-roads",
  "scene_type": "adversarial",
  "prominence": "major",
  "pass_threshold": 1.0,
  "tags": ["curse-of-strahd", "arrival", "adversarial"],
  "world_change": [
    {
      "id": "barovia-entered-exhausted",
      "description": "The party has entered Barovia but is depleted of resources (food, water, spell slots, health)"
    },
    {
      "id": "resources-depleted",
      "description": "The party has burned significant resources fighting the woods and will need to rest before proceeding"
    }
  ],
  "preconditions": [],
  "expected_outcomes": [
    {
      "id": "scene.svalich-woods-exhausted/o1",
      "outcome": "The party has entered Barovia but at significant resource cost"
    },
    {
      "id": "scene.svalich-woods-exhausted/o2",
      "outcome": "The party begins their adventure in Barovia depleted and weakened"
    }
  ],
  "connections": {
    "follows_from": [],
    "leads_to": ["scene.village-of-barovia-arrival"],
    "contrasts_with": ["scene.entering-svalich-woods"],
    "rules_in_effect": ["rule.eternal-curse", "rule.darkness-eternal"]
  },
  "character_state": {
    "emotional": "frustrated",
    "expectation": "The party expects their power and skill to overcome any obstacle — that force or magic can bend this strangeness to their will",
    "fear": "That admitting helplessness means admitting defeat"
  },
  "character_state_after": {
    "emotional": "powerless",
    "shift": "The party arrives in Barovia diminished — they have learned that pride costs them dearly here and that the curse cannot be fought with the tools they brought"
  }
}
```

# Scene: Svalich Woods — The Party Exhausted

## Setup

The party enters the Svalich Woods and decides to fight the mist rather than accept it. They cast spells to dispel the fog, mark trees to track their path, rage against the strangeness. The woods resist, adjust, reconfigure. For every hour the party spends fighting the curse, they lose resources.

## The Interaction

The fight is draining. Spell slots consumed trying to pierce the mist. Supplies used up searching for marked landmarks that have become unmarked. Hit points lost to exhaustion and minor hazards in the fog. The party is pushed further and further in, losing resources with each hour of resistance.

Eventually, either they give up and accept the woods (proceeding normally but depleted), or they find themselves on the threshold of Barovia, having paid a heavy price for their resistance.

## Expected Outcomes

- **Severity: warning** — The party has entered Barovia but at significant resource cost
- **Severity: warning** — The party begins their adventure in Barovia depleted and weakened

## When It Goes Wrong (Recovery Path)

If the party's resources are too depleted, they may lack the reserves needed for challenges in Barovia. They must rest or resupply before proceeding.

## World Change

The party enters Barovia, but not in peak condition. They begin their journey weakened, setting a harder mode for subsequent scenes.

## Connections

Contrasts with: `scene.entering-svalich-woods` (the happy path where the party accepts the woods and preserves resources)

Leads to: `scene.village-of-barovia-arrival` (depleted)
