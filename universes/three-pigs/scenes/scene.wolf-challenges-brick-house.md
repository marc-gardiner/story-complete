```json
{
  "id": "scene.wolf-challenges-brick-house",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "story-team",
  "primary_character": "character.third-pig",
  "location": "location.brick-house",
  "object": "object.shelter",
  "scene_type": [
    "standard",
    "happy-path"
  ],
  "prominence": "major",
  "pass_threshold": 1.0,
  "preconditions": [
    {
      "condition": "location.brick-house.system_state.structural_status == 'intact'"
    },
    {
      "condition": "character.third-pig is inside location.brick-house"
    },
    {
      "source": "scene.wolf-challenges-straw-house",
      "outcome": "first-pig-escaped"
    },
    {
      "source": "scene.wolf-challenges-stick-house",
      "outcome": "both-pigs-escaped"
    }
  ],
  "world_change": [
    {
      "id": "brick-house-held",
      "description": "location.brick-house has withstood the wolf's maximum breath-load; all three pigs are safe inside"
    }
  ],
  "tags": [
    "three-little-pigs",
    "poc",
    "fiction",
    "success-path"
  ],
  "expected_outcomes": [
    {
      "id": "scene.wolf-challenges-brick-house/o1",
      "outcome": "**The brick house holds** \u2014 `material_strength ({{location.system_state.material_strength}}) > breath_load ({{secondary_characters.0.context.breath_load}})`."
    },
    {
      "id": "scene.wolf-challenges-brick-house/o2",
      "outcome": "**All three pigs are inside the house when the wolf stops** \u2014 the scene's success condition includes all refugees, not only the primary character."
    },
    {
      "id": "scene.wolf-challenges-brick-house/o3",
      "outcome": "**The wolf stops applying load and leaves** \u2014 the threat has reached its capability ceiling."
    },
    {
      "id": "scene.wolf-challenges-brick-house/o4",
      "outcome": "**{{primary_character.name}} does not claim credit in a way that diminishes the siblings** \u2014 the emotional resolution requires acknowledgement, not vindication."
    },
    {
      "id": "scene.wolf-challenges-brick-house/o5",
      "outcome": "**The scene's tone is relief, not triumph** \u2014 the house held because of good design, not luck. The pigs are alive. That is enough. A triumphant scene here misreads what was at stake."
    }
  ],
  "connections": {
    "follows_from": [
      "scene.wolf-challenges-stick-house"
    ],
    "leads_to": [],
    "contrasts_with": [],
    "rules_in_effect": [
      "rule.structural-integrity"
    ]
  },
  "secondary_characters": [
    "character.big-bad-wolf",
    "character.second-pig",
    "character.first-pig"
  ],
  "character_state": {
    "emotional": "frightened",
    "expectation": "the house will hold \u2014 the design exceeds anything the wolf has demonstrated \u2014 but the wolf has not been wrong yet",
    "fear": "if the brick house fails, there is nowhere left to run and no plan left to execute"
  },
  "character_state_after": {
    "emotional": "relieved",
    "shift": "the house held not because of luck but because the design exceeded the threat; the third pig did not know the wolf's exact load \u2014 they only built beyond what they could imagine; that turns out to have been enough"
  }
}
```

# Scene: The Wolf Challenges the Brick House

The final challenge. The full cast is present: {{primary_character.name}} as the primary character, plus {{secondary_characters.1.name}}, {{secondary_characters.2.name}}, and the wolf. Three pigs in one house, one wolf outside, one rule governing the outcome.

`material_strength: {{location.system_state.material_strength}}`. `breath_load: {{secondary_characters.0.context.breath_load}}`. `{{location.system_state.material_strength}} > {{secondary_characters.0.context.breath_load}}`. The rule holds. The house holds.

The `pass_threshold` is `{{self.pass_threshold}}`. There is still no uncertainty.

## Setup

{{primary_character.name}}'s house. Fire in the hearth. Three pigs now, two more than the house was expected to need.

The preconditions are satisfied via the two prior scenes: `{{preconditions.2.source}}` produced `{{preconditions.2.outcome}}`; `{{preconditions.3.source}}` produced `{{preconditions.3.outcome}}`. Everyone who needed to arrive has arrived.

{{secondary_characters.1.name}} and {{secondary_characters.2.name}} have each watched one house fall. {{primary_character.name}} has watched zero — {{primary_character.name}} has only heard. But {{primary_character.name}} built this house knowing the wolf was real. The brick house was not a response to the threat; it was a response to the possibility of the threat. That foresight is now being tested.

The wolf arrives for the third time. It already knows straw and sticks were insufficient. It does not know the brick house yet.

## The Interaction

The wolf huffs and puffs.

The brick house does not move.

The wolf huffs again. The house absorbs the load. `material_strength: {{location.system_state.material_strength}}` versus `breath_load: {{secondary_characters.0.context.breath_load}}`. The safety margin is `{{location.system_state.material_strength}} - {{secondary_characters.0.context.breath_load}}` = `2`. The house is not barely holding. It is categorically holding.

The wolf stops. Not because it gave up as a decision — because it reached the ceiling of its capability. It cannot produce a `breath_load > {{secondary_characters.0.context.breath_load}}`. The house requires `material_strength > {{secondary_characters.0.context.breath_load}}`. The brick house has it. The wolf leaves.

Inside, the three pigs are alive.

{{primary_character.name}} does not say "I told you so." The house held. Everyone is inside it. That is the whole point.

## Expected Outcomes

- **The brick house holds** — `material_strength ({{location.system_state.material_strength}}) > breath_load ({{secondary_characters.0.context.breath_load}})`. `severity: blocking`
- **All three pigs are inside the house when the wolf stops** — the scene's success condition includes all refugees, not only the primary character. `severity: blocking`
- **The wolf stops applying load and leaves** — the threat has reached its capability ceiling. `severity: blocking`
- **{{primary_character.name}} does not claim credit in a way that diminishes the siblings** — the emotional resolution requires acknowledgement, not vindication. `severity: warning`
- **The scene's tone is relief, not triumph** — the house held because of good design, not luck. The pigs are alive. That is enough. A triumphant scene here misreads what was at stake. `severity: warning`

## When It Goes Wrong

**The brick house also collapses.** This violates `rule.structural-integrity` directly. `material_strength: {{location.system_state.material_strength}}` cannot fail against `breath_load: {{secondary_characters.0.context.breath_load}}`. If this scene were written with the house failing, the world model is broken and the rule node must be revisited.

**One of the secondary pigs is missing.** If {{secondary_characters.1.name}} or {{secondary_characters.2.name}} did not arrive — because an earlier scene's world_change failed to produce the `escaped` outcome — then the precondition `{{preconditions.3.outcome}}` is unsatisfied and this scene is not reachable as written. The integrity checker will flag the broken precondition chain.

**The story ends with unresolved resentment between the pigs.** The first and second pigs built with materials that failed. The third pig built with materials that held. If the story ends with that gap unacknowledged — with the siblings feeling diminished and the third pig feeling superior — the world_change is incomplete. The story resolved structurally but not emotionally.

## World Change

After this scene:

- `location.brick-house.system_state.structural_status` remains `intact`
- All three pigs have `prior_wolf_experience: true`
- The wolf has `encountered_resistant_shelter: true`
- The universe's central claim — that `material_strength > breath_load` is the survival criterion — has been tested across three variants and validated
- This is the terminal scene. There is no `leads_to`. The story ends here.

## Connections

- Follows from: `{{connections.follows_from.0}}`
- Rules in effect: `{{connections.rules_in_effect.0}}`
