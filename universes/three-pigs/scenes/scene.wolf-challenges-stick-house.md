```json
{
  "id": "scene.wolf-challenges-stick-house",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "story-team",
  "primary_character": "character.second-pig",
  "location": "location.stick-house",
  "object": "object.shelter",
  "scene_type": [
    "standard",
    "adversarial"
  ],
  "prominence": "major",
  "pass_threshold": 1.0,
  "preconditions": [
    {
      "condition": "location.stick-house.system_state.structural_status == 'intact'"
    },
    {
      "condition": "character.second-pig is inside location.stick-house"
    },
    {
      "source": "scene.wolf-challenges-straw-house",
      "outcome": "first-pig-escaped"
    }
  ],
  "world_change": [
    {
      "id": "both-pigs-escaped",
      "description": "character.first-pig and character.second-pig have fled the collapsed stick house and reached location.brick-house"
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
      "id": "scene.wolf-challenges-stick-house/o1",
      "outcome": "**The stick house collapses** \u2014 `material_strength ({{location.system_state.material_strength}}) <= breath_load ({{secondary_characters.0.context.breath_load}})`."
    },
    {
      "id": "scene.wolf-challenges-stick-house/o2",
      "outcome": "**Both pigs escape** \u2014 {{primary_character.name}} and {{secondary_characters.1.name}} both reach `{{connections.leads_to.0}}`."
    },
    {
      "id": "scene.wolf-challenges-stick-house/o3",
      "outcome": "**The scene correctly represents the increased resistance** \u2014 the stick house holds longer than the straw house before failing; the experience of the collapse is different even if the outcome is the same."
    },
    {
      "id": "scene.wolf-challenges-stick-house/o4",
      "outcome": "**{{primary_character.name}}'s moment of hope is present** \u2014 the brief pause before collapse is the scene's emotional core. A scene that collapses immediately, without that moment, fails to distinguish this from the straw scene."
    }
  ],
  "connections": {
    "follows_from": [
      "scene.wolf-challenges-straw-house"
    ],
    "leads_to": [
      "scene.wolf-challenges-brick-house"
    ],
    "contrasts_with": [],
    "rules_in_effect": [
      "rule.structural-integrity"
    ]
  },
  "secondary_characters": [
    "character.big-bad-wolf",
    "character.first-pig"
  ],
  "character_state": {
    "emotional": "scared",
    "expectation": "the stick house will hold \u2014 it is more than straw; the upgrade has to count for something",
    "fear": "the upgrade was not enough; the wolf will break through again and there will be nowhere left to run except the brick house"
  },
  "character_state_after": {
    "emotional": "despair",
    "shift": "the moment of hope \u2014 the walls resisting, just for a moment \u2014 made the collapse worse; knowing what was coming did not make it survivable"
  }
}
```

# Scene: The Wolf Challenges the Stick House

The second challenge. The primary character has changed — this scene is written from {{primary_character.name}}'s perspective, not the first pig's — but the structure is identical: same object (`{{self.object}}`), same rule (`{{connections.rules_in_effect.0}}`), different `material_strength`.

This scene has a cast of three: `{{primary_character.id}}`, `{{secondary_characters.0.id}}`, and `{{secondary_characters.1.id}}`. The first pig is now a secondary character — present, sheltered, watching.

The `pass_threshold` is `{{self.pass_threshold}}`. The physics are still deterministic.

## Setup

{{primary_character.name}} is inside the stick house with a guest — {{secondary_characters.1.name}}, who arrived breathless from the straw house collapse. The preconditions: `{{preconditions.0.condition}}`, `{{preconditions.1.condition}}`, and via `{{preconditions.2.source}}`: `{{preconditions.2.outcome}}`.

{{primary_character.name}} has heard what happened. {{secondary_characters.1.name}} told them. {{primary_character.name}} has checked their walls — `material_strength: {{location.system_state.material_strength}}` — and made a calculation: this is better than straw. It has to be enough.

The wolf arrives. It knocked once at the straw house. It knocks again here.

The stick house has `material_strength: {{location.system_state.material_strength}}`. The wolf has `breath_load: {{secondary_characters.0.context.breath_load}}`. The rule is unchanged. The math is: `{{location.system_state.material_strength}} <= {{secondary_characters.0.context.breath_load}}`.

{{primary_character.name}}'s upgrade was real. It was not enough.

## The Interaction

The wolf huffs and puffs.

The stick house resists longer than the straw house did. There is a moment — just a moment — where {{primary_character.name}} believes the walls will hold. They don't. The interlocked sticks flex, then separate. The braced corners hold until they don't.

Two pigs run this time. They run together toward the only remaining shelter.

## Expected Outcomes

- **The stick house collapses** — `material_strength ({{location.system_state.material_strength}}) <= breath_load ({{secondary_characters.0.context.breath_load}})`. `severity: blocking`
- **Both pigs escape** — {{primary_character.name}} and {{secondary_characters.1.name}} both reach `{{connections.leads_to.0}}`. `severity: blocking`
- **The scene correctly represents the increased resistance** — the stick house holds longer than the straw house before failing; the experience of the collapse is different even if the outcome is the same. `severity: warning`
- **{{primary_character.name}}'s moment of hope is present** — the brief pause before collapse is the scene's emotional core. A scene that collapses immediately, without that moment, fails to distinguish this from the straw scene. `severity: warning`

## When It Goes Wrong

**{{primary_character.name}} believed the upgrade was sufficient and the scene treats their failure as comeuppance.** It isn't. {{primary_character.name}} did more than {{secondary_characters.1.name}} and it still wasn't enough. The failure here is not a lesson about insufficient effort — it is a lesson about whether the right variable was controlled. Both the straw and stick house scenes fail for the same reason: `material_strength` was below the threshold. The magnitude of effort is irrelevant to the rule.

**The first pig's presence is ignored.** {{secondary_characters.1.name}} is inside this house. Their reaction to watching a second shelter collapse — having already survived the first — is part of the scene's texture. A scene that forgets the secondary character is a scene that loses a dimension of emotional truth.

**The scene's tone matches the first scene exactly.** It shouldn't. The first collapse was a shock. The second collapse is confirmation. The characters know what is coming this time. Their experience of the same event is different.

## World Change

After this scene:

- `location.stick-house.system_state.structural_status` → `collapsed`
- `location.stick-house` is no longer habitable
- Both {{primary_character.name}} and {{secondary_characters.1.name}} now have `prior_wolf_experience: true` and `houses_lost: 1` respectively (`houses_lost: 2` for {{secondary_characters.1.name}})
- Both pigs are now inside `location.brick-house` (preconditions for the final challenge satisfied)
- The world now knows that `material_strength: {{location.system_state.material_strength}}` also fails

## Connections

- Follows from: `{{connections.follows_from.0}}`
- Leads to: `{{connections.leads_to.0}}`
- Rules in effect: `{{connections.rules_in_effect.0}}`
