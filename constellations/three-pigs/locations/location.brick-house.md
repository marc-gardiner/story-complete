```json
{
  "id": "location.brick-house",
  "type": "location",
  "version": "1.0",
  "status": "active",
  "owned_by": "story-team",
  "tags": ["three-little-pigs", "poc", "fiction"],
  "system_state": {
    "occupant": "character.third-pig",
    "material_strength": 5,
    "structural_status": "intact",
    "wolf_present": false,
    "refugee_capacity": 2
  },
  "connections": {
    "reached_from": ["location.stick-house"],
    "leads_to": [],
    "characters_who_visit": ["character.third-pig", "character.second-pig", "character.first-pig", "character.big-bad-wolf"],
    "objects_present": ["object.shelter"],
    "rules_in_effect": ["rule.structural-integrity"]
  }
}
```

# Location: The Brick House

## What This Place Is

The third house. It took the longest to build and it is the last location in the story. The walls are brick — mortared, level, built with no urgency and absolute care. The `material_strength` is `{{self.system_state.material_strength}}`.

This is the final state of the world. There is no `leads_to` because there is nowhere left to go. Either everyone survives here or the story has no ending.

The `refugee_capacity` of `{{self.system_state.refugee_capacity}}` is not a coincidence. The third pig built a house big enough for guests before knowing whether guests would come.

## The Atmosphere

Dense and quiet. The walls absorb sound. The wolf's breathing, audible from outside the straw house, is a distant thump against these walls. Inside, it is warm. The third pig had a fire going before the siblings arrived — not because they knew, but because they are always prepared.

When the two refugees arrive, the brick house changes: it becomes the last shelter. Every pig who made it here is evidence that the wolf did its worst and the math held. The atmosphere is not triumphant. It is relieved.

## What Is Present Here

`{{connections.objects_present.0}}` — the brick variant. The `material_strength` of `{{self.system_state.material_strength}}` exceeds the wolf's `breath_load` of `3` by a margin of `{{self.system_state.material_strength}} - 3 = 2`. The margin is not waste — it is the system's proof of correctness.

The rule in effect is `{{connections.rules_in_effect.0}}`. This location is the only place in the story where the rule's outcome is: shelter holds. That outcome is what the whole story is testing for.

## How You Arrive

From `{{connections.reached_from.0}}`, carrying the knowledge of two collapsed houses. You arrive as part of a group that has been reduced to the last option. The third pig opens the door without surprise.

## How You Leave

You don't. This location has no `leads_to`. The story ends here.

## Connections

- Reached from: `{{connections.reached_from.0}}`
- Characters who visit: `{{connections.characters_who_visit.0}}`, `{{connections.characters_who_visit.1}}`, `{{connections.characters_who_visit.2}}`, `{{connections.characters_who_visit.3}}`
- Rules in effect: `{{connections.rules_in_effect.0}}`
