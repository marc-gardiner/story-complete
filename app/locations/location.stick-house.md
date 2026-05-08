```json
{
  "id": "location.stick-house",
  "type": "location",
  "version": "1.0",
  "status": "active",
  "owned_by": "story-team",
  "tags": ["three-little-pigs", "poc", "fiction"],
  "system_state": {
    "occupant": "character.second-pig",
    "material_strength": 2,
    "structural_status": "intact",
    "wolf_present": false,
    "refugee_capacity": 1
  },
  "connections": {
    "reached_from": ["location.straw-house"],
    "leads_to": ["location.brick-house"],
    "characters_who_visit": ["character.second-pig", "character.first-pig", "character.big-bad-wolf"],
    "objects_present": ["object.shelter"],
    "rules_in_effect": ["rule.structural-integrity"]
  }
}
```

# Location: The Stick House

## What This Place Is

The second house. It took longer to build and it shows. The walls are sticks — interlocked, braced at the corners, more deliberate than the first house. The `material_strength` is `{{self.system_state.material_strength}}`. Against a load of `{{self.system_state.material_strength}}` or less, the house holds. Against anything more, it doesn't.

This location has a `refugee_capacity` of `{{self.system_state.refugee_capacity}}` — the second pig anticipated a guest. Whether this was optimism or contingency planning is a question the second pig has not examined closely.

## The Atmosphere

Sturdier than the straw house. The floor doesn't shift when you walk. The walls have enough mass that sound behaves differently inside — more enclosed, more real. The second pig furnished it better. There are two chairs.

When the first pig arrives, breathless and houseless, the second house absorbs the news without changing its atmosphere. There is still room. There is still a door to close. The wolf is not here yet.

When the wolf arrives, the atmosphere changes: the walls that felt solid now feel like a promise about to be tested.

## What Is Present Here

`{{connections.objects_present.0}}` — the stick variant. The test here is whether an upgrade from `material_strength: 1` to `material_strength: {{self.system_state.material_strength}}` is sufficient.

The rule in effect is `{{connections.rules_in_effect.0}}`. The answer is already determined by the math: wolf `breath_load: 3`, house `material_strength: {{self.system_state.material_strength}}`. The scene exists to make the experience of that answer concrete.

## How You Arrive

From `{{connections.reached_from.0}}`, carrying only what you were wearing when the straw house fell. You arrive at the stick house seeking refuge. The second pig opens the door.

## How You Leave

If the house holds: you remain. (This does not happen here — see `rule.structural-integrity`.)

If the house falls: both pigs run. The only path forward is `{{connections.leads_to.0}}`. They arrive together, carrying the compound knowledge that neither straw nor sticks were enough.

## Connections

- Reached from: `{{connections.reached_from.0}}`
- Leads to: `{{connections.leads_to.0}}`
- Characters who visit: `{{connections.characters_who_visit.0}}`, `{{connections.characters_who_visit.1}}`, `{{connections.characters_who_visit.2}}`
- Rules in effect: `{{connections.rules_in_effect.0}}`
