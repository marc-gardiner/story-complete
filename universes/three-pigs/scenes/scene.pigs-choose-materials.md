```json
{
  "id": "scene.pigs-choose-materials",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "story-team",
  "primary_character": "character.third-pig",
  "location": "location.building-grounds",
  "object": "object.shelter",
  "scene_type": "threshold",
  "prominence": "major",
  "pass_threshold": 1.0,
  "preconditions": [
    {
      "condition": "location.building-grounds.system_state.shelters_built == 0"
    },
    {
      "condition": "location.building-grounds.system_state.wolf_arrived == false"
    },
    {
      "condition": "all three pigs are present at location.building-grounds"
    }
  ],
  "tags": [
    "three-little-pigs",
    "poc",
    "fiction"
  ],
  "expected_outcomes": [
    {
      "id": "scene.pigs-choose-materials/o1",
      "outcome": "**Each pig's material choice is traceable to a distinct but coherent reasoning** — efficiency, proportionality, maximum caution — none of which is framed as foolish."
    },
    {
      "id": "scene.pigs-choose-materials/o2",
      "outcome": "**The three shelters are built** — world_change `shelters_built: 3` is produced; this is the precondition for the entry conditions of `story.three-pigs-survival`."
    },
    {
      "id": "scene.pigs-choose-materials/o3",
      "outcome": "**{{primary_character.name}}'s invitation is explicit** — \"if yours falls, come to mine\" must be said (or clearly implied); it is the narrative permission that enables the later preconditions `first-pig-escaped` and `both-pigs-escaped`."
    },
    {
      "id": "scene.pigs-choose-materials/o4",
      "outcome": "**`rule.structural-integrity` is present but not yet activated** — the rule governs what will happen; the pigs cannot query it; the scene acknowledges the rule's existence in the world without making it visible to the characters."
    }
  ],
  "connections": {
    "follows_from": [],
    "leads_to": [
      "scene.wolf-challenges-straw-house"
    ],
    "contrasts_with": [],
    "rules_in_effect": [
      "rule.structural-integrity"
    ]
  },
  "world_change": [
    {
      "id": "shelters-built",
      "description": "All three shelters are constructed; building-grounds.system_state.shelters_built is 3 and all pigs have dispersed to their respective locations"
    },
    {
      "id": "invitation-recorded",
      "description": "Third pig's invitation — come to mine if yours falls — is part of the shared world state; enables the later preconditions first-pig-escaped and both-pigs-escaped"
    }
  ],
  "secondary_characters": [
    "character.first-pig",
    "character.second-pig"
  ],
  "character_state": {
    "emotional": "optimistic",
    "expectation": "the shelters will stand; the threat, if it comes, will be manageable",
    "fear": "building beyond what is necessary and looking foolish for it"
  },
  "character_state_after": {
    "emotional": "peaceful",
    "shift": "the choice is made and cannot be unmade; the third pig built beyond what they could prove was necessary, and that feels right"
  }
}
```

# Scene: The Pigs Choose Their Materials

The three pigs are together at `location.building-grounds`. No shelters exist. The wolf has not appeared. This is the only scene in the universe where the outcome is not yet determined — where the physics of `rule.structural-integrity` are not yet in play because no object has been built to test against them.

The scene is also the only one where all three pigs make a consequential decision. In the challenge scenes, they respond to a threat. Here, they are acting without confirmed threat information, each according to their own theory of sufficient protection.

## Setup

The pigs are establishing their building sites. They each have access to the same general landscape — straw, sticks, bricks are all available. The question is not what is accessible but what each pig believes is enough.

{{primary_character.name}} has been thinking about this longer than the others. {{primary_character.name}} chose brick — `material_strength: {{location.brick-house.system_state.material_strength}}` — not because {{primary_character.name}} knows the wolf's `breath_load` but because {{primary_character.name}} is building against a threat they cannot quantify. When you do not know the threat level, you build to exceed what you can imagine.

{{secondary_characters.0.name}} is pragmatic and in a hurry. Straw is fast. The shelter will be up before the afternoon. `material_strength: {{location.straw-house.system_state.material_strength}}`. If the threat turns out to be light, straw is fine. If the threat turns out to be severe, that will become apparent and can be addressed then. {{secondary_characters.0.name}} is betting on proportionality.

{{secondary_characters.1.name}} is in between. Sticks are more work than straw and less work than brick. `material_strength: {{location.stick-house.system_state.material_strength}}`. Reasonable, {{secondary_characters.1.name}} thinks. Not extravagant, not reckless. The threat is probably real but probably manageable. The stick house is the bet that the threat is manageable.

None of them are wrong, given the information they have. The threat does not yet exist in their experience — it exists only in the rule node that none of them can read.

## The Interaction

The three pigs talk. {{secondary_characters.0.name}} argues for efficiency — why spend weeks on a shelter when straw can be up in a day? {{secondary_characters.1.name}} advocates for the middle path — sticks are more work but more durable. {{primary_character.name}} says: I want to be sure. If the threat exceeds what either of you built, you will come to my house. Build it so there is room.

There is no argument. They are not competing. They are three reasonable pigs making three different bets against an uncertain threat. They disperse.

The pigs build their shelters. Time passes. The shelters rise. The world changes from `shelters_built: 0` to `shelters_built: 3`. `location.building-grounds.system_state.pigs_together` becomes `false`. The wolf arrives.

This scene completes when all three shelters are built and all three pigs are at their respective locations.

## Expected Outcomes

- **Each pig's material choice is traceable to a distinct but coherent reasoning** — efficiency, proportionality, maximum caution — none of which is framed as foolish. `severity: blocking`
- **The three shelters are built** — world_change `shelters_built: 3` is produced; this is the precondition for the entry conditions of `story.three-pigs-survival`. `severity: blocking`
- **{{primary_character.name}}'s invitation is explicit** — "if yours falls, come to mine" must be said (or clearly implied); it is the narrative permission that enables the later preconditions `first-pig-escaped` and `both-pigs-escaped`. `severity: blocking`
- **`rule.structural-integrity` is present but not yet activated** — the rule governs what will happen; the pigs cannot query it; the scene acknowledges the rule's existence in the world without making it visible to the characters. `severity: warning`

## When It Goes Wrong

**One pig is framed as obviously wrong.** If the prose treats {{secondary_characters.0.name}}'s straw choice as laziness, the story collapses into a morality tale. {{secondary_characters.0.name}} is not lazy — {{secondary_characters.0.name}} is optimising under uncertainty. The straw house fails not because of character failure but because of physics. This distinction is what makes the Three Pigs POC interesting as an Story Complete model.

**The pigs do not communicate.** They choose their materials in isolation with no shared understanding. {{primary_character.name}}'s invitation is never extended. When the wolf arrives at the straw house, {{secondary_characters.0.name}} has nowhere to go — the precondition for `scene.wolf-challenges-stick-house` and `scene.wolf-challenges-brick-house` is unsatisfied. The precondition chain breaks.

**The scene ends before the shelters are built.** The scene models the decision, not the construction. The world_change requires all three shelters to exist. If the scene concludes with the pigs dispersing but the shelters not yet built, the next scene cannot begin.

## World Change

After this scene:

- `location.building-grounds.system_state.shelters_built: 3` — all shelters exist
- `location.building-grounds.system_state.pigs_together: false` — the pigs have dispersed
- `character.first-pig` is at `location.straw-house`
- `character.second-pig` is at `location.stick-house`
- `character.third-pig` is at `location.brick-house`
- {{primary_character.name}}'s invitation is recorded as a world state: all three pigs know to come to `location.brick-house` if their shelter fails
- The wolf arrives — the entry conditions for `story.three-pigs-survival` are now fully satisfied

## Connections

- Leads to: `{{connections.leads_to.0}}`
- Rules in effect: `{{connections.rules_in_effect.0}}` (present but not yet testable)
