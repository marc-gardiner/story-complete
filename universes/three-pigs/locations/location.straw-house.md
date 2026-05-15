```json
{
  "id": "location.straw-house",
  "type": "location",
  "version": "1.0",
  "status": "active",
  "owned_by": "story-team",
  "tags": ["three-little-pigs", "poc", "fiction"],
  "system_state": {
    "occupant": "character.first-pig",
    "material_strength": 1,
    "structural_status": "intact",
    "wolf_present": false
  },
  "connections": {
    "reached_from": [],
    "leads_to": ["location.stick-house"],
    "characters_who_visit": ["character.first-pig", "character.big-bad-wolf"],
    "objects_present": ["object.shelter"],
    "rules_in_effect": ["rule.structural-integrity"]
  }
}
```

# Location: The Straw House

## What This Place Is

The first house. It went up in an afternoon. The walls are straw — bundled, stacked, tied with twine — and they stand because nothing has pushed them yet. The `material_strength` is `{{self.system_state.material_strength}}`. Against a load of `{{self.system_state.material_strength}}` or less, the house holds. Against anything more, it doesn't.

This location only exists during the window between completion and the wolf's arrival. After `scene.wolf-challenges-straw-house`, this location transitions: the system state `structural_status` changes from `intact` to `collapsed`, and the location is no longer habitable. The `leads_to` connection is not metaphorical — it is the only path forward.

## The Atmosphere

Inside: warmth, fresh straw, the smell of something built. The first pig is pleased. There is a small satisfaction in finishing — in having a door to close. The house feels more solid from inside than from outside.

Outside: the walls are clearly straw. A visitor who understood structural loads would not mistake this for security. The wolf does not need to be an expert — it just needs to breathe.

## What Is Present Here

`{{connections.objects_present.0}}` — the primary object of every shelter scene. The shelter is the thing being tested. This location is the test environment for the straw variant.

The rule in effect is `{{connections.rules_in_effect.0}}`. This location's `material_strength` of `{{self.system_state.material_strength}}` is the input to that rule's assertion.

## How You Arrive

You build it. There is no prior location in the `reached_from` list because the first pig starts here — this is the opening state of the story, not a destination reached from somewhere else.

The wolf arrives from off-map, drawn by the presence of prey.

## How You Leave

If the wolf does not come: you stay, comfortable, in a straw house.

If the wolf comes and the house holds: the wolf leaves frustrated. (This does not happen at this location — `rule.structural-integrity` makes the outcome deterministic given the material strength and breath load values.)

If the wolf comes and the house falls: you run. The only path is `{{connections.leads_to.0}}`. The pig arrives there carrying nothing except the knowledge that straw was not enough.

## Connections

- Leads to: `{{connections.leads_to.0}}`
- Characters who visit: `{{connections.characters_who_visit.0}}`, `{{connections.characters_who_visit.1}}`
- Rules in effect: `{{connections.rules_in_effect.0}}`
