```json
{
  "id": "scene.wolf-challenges-straw-house",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "story-team",
  "primary_character": "character.first-pig",
  "location": "location.straw-house",
  "object": "object.shelter",
  "scene_type": [
    "standard",
    "adversarial"
  ],
  "prominence": "major",
  "pass_threshold": 1.0,
  "preconditions": [
    {
      "condition": "location.straw-house.system_state.structural_status == 'intact'"
    },
    {
      "condition": "character.first-pig is inside location.straw-house"
    }
  ],
  "world_change": [
    {
      "id": "first-pig-escaped",
      "description": "character.first-pig has fled the collapsed straw house and reached safety at the next shelter"
    }
  ],
  "tags": [
    "three-little-pigs",
    "poc",
    "fiction",
    "adversarial"
  ],
  "expected_outcomes": [
    {
      "id": "scene.wolf-challenges-straw-house/o1",
      "outcome": "**The straw house collapses** \u2014 the rule assertion `material_strength ({{location.system_state.material_strength}}) <= breath_load ({{secondary_characters.0.context.breath_load}})` produces `structural_status: collapsed`."
    },
    {
      "id": "scene.wolf-challenges-straw-house/o2",
      "outcome": "**{{primary_character.name}} escapes** \u2014 the character is not captured; only the shelter fails."
    },
    {
      "id": "scene.wolf-challenges-straw-house/o3",
      "outcome": "**The scene transitions to `{{connections.leads_to.0}}`** \u2014 the world state after this scene sets the preconditions for the next challenge."
    },
    {
      "id": "scene.wolf-challenges-straw-house/o4",
      "outcome": "**The wolf does not pursue** \u2014 the threat is stationary (breath-based, not chase-based)."
    }
  ],
  "connections": {
    "follows_from": [],
    "leads_to": [
      "scene.wolf-challenges-stick-house"
    ],
    "contrasts_with": [],
    "rules_in_effect": [
      "rule.structural-integrity"
    ]
  },
  "secondary_characters": [
    "character.big-bad-wolf"
  ],
  "character_state": {
    "emotional": "anxious",
    "expectation": "the house will hold \u2014 it was sufficient when built",
    "fear": "the threat is real and the straw will not be enough"
  },
  "character_state_after": {
    "emotional": "overwhelmed",
    "shift": "the bet was placed and lost; the world now has a measured threat and the first pig is running toward someone else's shelter"
  }
}
```

# Scene: The Wolf Challenges the Straw House

This is the first of three structurally identical challenges. Same object (`{{self.object}}`), same threat, same rule (`{{connections.rules_in_effect.0}}`). The only variable is the shelter's `material_strength`.

The `pass_threshold` is `{{self.pass_threshold}}`. There is no uncertainty here. The physics of this world are deterministic. The expected outcome is the only possible outcome.

## Setup

{{primary_character.name}} is inside the straw house. The door is closed. The preconditions are both satisfied: `{{preconditions.0.condition}}` and `{{preconditions.1.condition}}`.

{{primary_character.name}} hears a knock. Then a voice: "Little pig, little pig, let me come in." {{primary_character.name}} says no. {{primary_character.name}} is not afraid yet — just cautious. The house has never been tested before. {{primary_character.name}} does not know that this is a test.

The wolf has a `breath_load` of `{{secondary_characters.0.context.breath_load}}`. The house has a `material_strength` of `{{location.system_state.material_strength}}`. The rule `{{connections.rules_in_effect.0}}` states: if `material_strength <= breath_load`, the shelter collapses.

`{{location.system_state.material_strength}} <= {{secondary_characters.0.context.breath_load}}` is true. This scene's outcome is determined before the wolf exhales.

## The Interaction

The wolf huffs and puffs.

The straw house — the one {{primary_character.name}} built in an afternoon, the one that felt warm and solid from inside — comes apart. Not dramatically. There is no explosion. The walls simply stop being walls. They become loose straw again. The door stops being a door.

{{primary_character.name}} runs.

The wolf does not follow. The wolf is not fast and the pig is. The wolf's capability is breath load, not pursuit. {{primary_character.name}} escapes to `{{connections.leads_to.0}}`.

## Expected Outcomes

- **The straw house collapses** — the rule assertion `material_strength ({{location.system_state.material_strength}}) <= breath_load ({{secondary_characters.0.context.breath_load}})` produces `structural_status: collapsed`. `severity: blocking`
- **{{primary_character.name}} escapes** — the character is not captured; only the shelter fails. `severity: blocking`
- **The scene transitions to `{{connections.leads_to.0}}`** — the world state after this scene sets the preconditions for the next challenge. `severity: blocking`
- **The wolf does not pursue** — the threat is stationary (breath-based, not chase-based). `severity: warning`

## When It Goes Wrong

**The house inexplicably holds.** If a straw house with `material_strength: {{location.system_state.material_strength}}` holds against `breath_load: {{secondary_characters.0.context.breath_load}}`, the rule `{{connections.rules_in_effect.0}}` has been violated. This is not an alternate outcome — it is an error in the world model.

**{{primary_character.name}} does not escape.** If the pig cannot run before the wolf redirects its capabilities, the story terminates here. This is a blocking failure — not because it is narratively wrong, but because it makes `scene.wolf-challenges-stick-house` and `scene.wolf-challenges-brick-house` unreachable, orphaning the remainder of the story.

**The scene treats the collapse as comedy.** {{primary_character.name}}'s house failing is loss, not punchline. A scene that plays the collapse for laughs without acknowledging the genuine shock of having been wrong about something you trusted produces a character who cannot carry the emotional weight required for the third scene.

## World Change

After this scene:

- `location.straw-house.system_state.structural_status` → `collapsed`
- `location.straw-house` is no longer a habitable location
- {{primary_character.name}} now has `prior_wolf_experience: true` and `houses_lost: 1`
- {{primary_character.name}} is now inside `location.stick-house` (precondition satisfied for the next challenge)
- The world knows that `object.shelter` with `material_strength: {{location.system_state.material_strength}}` fails against the wolf

## Connections

- Leads to: `{{connections.leads_to.0}}`
- Rules in effect: `{{connections.rules_in_effect.0}}`
