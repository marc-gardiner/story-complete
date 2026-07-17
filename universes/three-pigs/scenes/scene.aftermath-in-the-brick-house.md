```json
{
  "id": "scene.aftermath-in-the-brick-house",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "story-team",
  "primary_character": "character.third-pig",
  "location": "location.brick-house",
  "object": "object.shelter",
  "scene_type": "resolution",
  "prominence": "major",
  "pass_threshold": 1.0,
  "preconditions": [
    {
      "source": "scene.wolf-challenges-brick-house",
      "outcome": "brick-house-held"
    },
    {
      "condition": "all three pigs are inside location.brick-house"
    },
    {
      "condition": "the wolf has left"
    }
  ],
  "tags": [
    "three-little-pigs",
    "poc",
    "fiction"
  ],
  "expected_outcomes": [
    {
      "id": "scene.aftermath-in-the-brick-house/o1",
      "outcome": "**All three pigs acknowledge what happened without blame** — the first two pigs' choices are acknowledged as choices that did not hold, not as mistakes of character; {{primary_character.name}}'s choice is acknowledged as having worked, without framing it as superiority."
    },
    {
      "id": "scene.aftermath-in-the-brick-house/o2",
      "outcome": "**{{primary_character.name}}'s invitation is honoured** — the shelter is shared; the world state from `scene.pigs-choose-materials` (\"come to mine if yours falls\") is resolved here."
    },
    {
      "id": "scene.aftermath-in-the-brick-house/o3",
      "outcome": "**The wolf's departure is confirmed as permanent for now** — the pigs do not know if the wolf will return; the scene acknowledges this uncertainty without leaving it as unresolved tension; for now, they are safe."
    },
    {
      "id": "scene.aftermath-in-the-brick-house/o4",
      "outcome": "**The emotional resolution is relief, not triumph** — the brick house held because of good design under uncertainty; the tone acknowledges that a different bet — a stronger wolf, a weaker batch of bricks — could have produced a different outcome."
    },
    {
      "id": "scene.aftermath-in-the-brick-house/o5",
      "outcome": "**The story's claim about `rule.structural-integrity` is fully demonstrated** — the rule has now been tested across three inputs (straw failed, sticks failed, brick held); the world_effects of `story.three-pigs-survival` are complete."
    }
  ],
  "connections": {
    "follows_from": [
      "scene.wolf-challenges-brick-house"
    ],
    "leads_to": [],
    "contrasts_with": [],
    "rules_in_effect": [
      "rule.structural-integrity"
    ]
  },
  "world_change": [
    {
      "id": "survivors-sheltered",
      "description": "All three pigs are safely inside the brick house after the wolf's departure; this is the stable terminal world state of the survival story"
    },
    {
      "id": "prior-wolf-experience-recorded",
      "description": "All three pigs now have prior_wolf_experience: true; first and second pig have shelter_destroyed: true; third pig has shelter_intact: true"
    }
  ],
  "secondary_characters": [
    "character.first-pig",
    "character.second-pig"
  ],
  "character_state": {
    "emotional": "peaceful",
    "expectation": "the silence means the wolf is gone; what comes next is figuring out how three pigs share a house built for one",
    "fear": "that the others will feel diminished by what happened; that gratitude will curdle into resentment"
  },
  "character_state_after": {
    "emotional": "fulfilled",
    "shift": "the invitation was extended at the building grounds and honoured here; the house did what it was built to do; that is enough — the third pig does not need it to mean more than that"
  }
}
```

# Scene: Aftermath in the Brick House

The wolf has left. The house held. Three pigs are inside it. This is what happens next.

The challenge scenes are about physics — material strength versus breath load. This scene is about what the pigs do with the fact that the physics resolved as they did. `{{primary_character.name}}`'s design was right. {{secondary_characters.0.name}}'s and {{secondary_characters.1.name}}'s were not. All three are alive. That is the outcome. This scene asks what that outcome means for the three of them together.

## Setup

The wolf stopped at the door of `location.brick-house`. It applied maximum breath load. The house did not move. The wolf left. The pigs heard it leave.

Preconditions are satisfied: `{{preconditions.0.source}}` produced `{{preconditions.0.outcome}}`, `{{preconditions.1.condition}}`, `{{preconditions.2.condition}}`.

Inside the house: {{primary_character.name}}, who built it. {{secondary_characters.0.name}}, who watched one house fall and ran. {{secondary_characters.1.name}}, who watched two houses fall and ran. All three are alive because one of them built a shelter that exceeded the threat level. The other two are alive because they had somewhere to run to.

Nobody in the house is in the mood to debate material science.

## The Interaction

The first thing that happens after the wolf leaves is silence. The pigs listen. The wolf does not come back. The silence becomes long enough to be safe.

{{secondary_characters.0.name}} says something first — probably something acknowledging that straw was not enough. Not an apology. An acknowledgement. {{secondary_characters.1.name}} adds something similar about sticks. {{primary_character.name}} does not say "I told you so." The house held. That is the point. What {{primary_character.name}} says, instead, is: "Stay as long as you need to."

The three pigs are going to live in this house for a while. Not because it is the plan, but because the plan changed when the wolf arrived. {{secondary_characters.0.name}}'s house is straw on the ground. {{secondary_characters.1.name}}'s house is sticks on the ground. `location.brick-house` is the only shelter with `structural_status: intact`. The world has resolved, unexpectedly, into three pigs sharing one structure that was built for one.

The brick house has room. {{primary_character.name}} said so at `location.building-grounds`. The invitation was real.

## Expected Outcomes

- **All three pigs acknowledge what happened without blame** — the first two pigs' choices are acknowledged as choices that did not hold, not as mistakes of character; {{primary_character.name}}'s choice is acknowledged as having worked, without framing it as superiority. `severity: blocking`
- **{{primary_character.name}}'s invitation is honoured** — the shelter is shared; the world state from `scene.pigs-choose-materials` ("come to mine if yours falls") is resolved here. `severity: blocking`
- **The wolf's departure is confirmed as permanent for now** — the pigs do not know if the wolf will return; the scene acknowledges this uncertainty without leaving it as unresolved tension; for now, they are safe. `severity: blocking`
- **The emotional resolution is relief, not triumph** — the brick house held because of good design under uncertainty; the tone acknowledges that a different bet — a stronger wolf, a weaker batch of bricks — could have produced a different outcome. `severity: warning`
- **The story's claim about `rule.structural-integrity` is fully demonstrated** — the rule has now been tested across three inputs (straw failed, sticks failed, brick held); the world_effects of `story.three-pigs-survival` are complete. `severity: warning`

## When It Goes Wrong

**{{primary_character.name}} takes credit in a way that diminishes the others.** The scene collapses into "I was right and you were wrong." The first and second pig's choices were rational under uncertainty — they just chose thresholds that did not exceed the wolf's load. Being correct about the threat level does not make {{primary_character.name}} wiser; it makes {{primary_character.name}} luckier in their assumptions. A scene that does not honour this is a morality tale pretending to be a structural analysis.

**The scene ignores the unresolved world state.** The wolf is gone — but not necessarily gone forever. If the scene closes with complete confidence that the wolf will not return, it is over-resolving. The pigs are alive. They are safe for now. That is the honest version of the ending.

**The three pigs separate immediately.** {{secondary_characters.0.name}} and {{secondary_characters.1.name}} return to their destroyed houses. {{primary_character.name}} is alone in the brick house. The world state — `structural_status: destroyed` for both other locations — makes returning to those locations irrational. The pigs should acknowledge that they are, at least for the near future, sharing this one house.

## World Change

After this scene:

- The three-pigs story is complete: `rule.structural-integrity` has been empirically validated across three inputs, the characters are alive, and the emotional arc (uncertainty → threat → test → resolution) is closed
- `all three pigs are inside location.brick-house` is the stable world state: this is where they are
- `character.first-pig` and `character.second-pig` have `prior_wolf_experience: true` and `shelter_destroyed: true`
- `character.third-pig` has `prior_wolf_experience: true` and `shelter_intact: true`
- The wolf is absent; its `encountered_resistant_shelter` state makes a return encounter a different story (not modelled in this universe)
- This is the terminal scene of `story.three-pigs-survival`. The story has no `leads_to`.

## Connections

- Follows from: `{{connections.follows_from.0}}`
- Rules in effect: `{{connections.rules_in_effect.0}}` (validated, not under active test)
