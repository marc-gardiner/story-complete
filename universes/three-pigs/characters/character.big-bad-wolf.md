```json
{
  "id": "character.big-bad-wolf",
  "type": "character",
  "version": "1.0",
  "status": "active",
  "owned_by": "story-team",
  "name": "the Wolf",
  "aliases": ["Big Bad Wolf"],
  "family_relationships": "none",
  "true_identity": "none",
  "backstory_source": "The Three Little Pigs, traditional folk tale — no backstory given; the wolf appears fully-formed as a predatory threat with no origin story stated in the source",
  "motivation_source": "The Three Little Pigs, traditional folk tale — motivation implied by predator-prey framing; the wolf pursues the pigs to eat them",
  "tags": ["three-little-pigs", "poc", "fiction", "antagonist"],
  "context": {
    "breath_load": 3,
    "motivation": "hunger",
    "persistence": "high — will not stop until a shelter stops them",
    "learning_behaviour": "escalates method when approach fails; does not give up after first refusal",
    "known_limitation": "cannot breach a shelter with material_strength >= breath_load"
  },
  "connections": {
    "appears_in": ["story.three-pigs-survival"],
    "shares_scenes_with": ["character.first-pig", "character.second-pig", "character.third-pig"]
  }
}
```

# Character: The Wolf

## Who They Are

{{self.name}} is hungry and persistent. (The Three Little Pigs, traditional folk tale — the wolf attempts each house in sequence without abandoning pursuit.) {{self.name}} does not hate the pigs — {{self.name}} is simply a predator who has found prey behind increasingly resistant walls. (universe interpretation — motivation not explicitly stated in source)

{{self.name}} has a `breath_load` of `{{self.context.breath_load}}`, which is the single fact that determines everything else in these scenes. (universe model — not stated in source; scale derived from narrative outcomes: straw and sticks fall, brick holds)

{{self.name}} is not cruel. {{self.name}} is not evil. {{self.name}} is a force. Understanding this is the difference between reading the Three Little Pigs as a moral fable and reading it as a design problem. (universe interpretation — moral framing not stated in source)

## What They Want

To eat. (The Three Little Pigs, traditional folk tale — implied by predator-prey relationship.) More specifically: to breach the shelters. {{self.name}} will apply exactly as much force as it takes, up to the limits of their capacity. If a shelter holds, {{self.name}} stops — not because {{self.name}} gave up, but because {{self.name}} reached the ceiling of what their capability can achieve. (The Three Little Pigs, traditional folk tale — wolf gives up when the brick house withstands the attack)

## What Frustrates Them

Being stopped. Straw gave way. Sticks gave way. Brick does not. (The Three Little Pigs, traditional folk tale — sequential collapse of straw and stick houses; brick house holds.) The inability to process the third shelter is not a crisis for the wolf — it is simply the edge of the wolf's capability, experienced as frustration. (universe interpretation — internal state not stated in source)

## How They Think

{{self.name}} is goal-directed and sequential: verbal demand, then breath attack applied to the shelter. (The Three Little Pigs, traditional folk tale — "Little pig, little pig, let me come in" followed by "I'll huff and I'll puff...") {{self.name}} does not model the pigs' psychology or plan beyond the immediate obstacle. {{self.name}} is capable but not strategic. (universe interpretation — inner strategy not stated in source)

This is the key design insight: a threat does not need to be intelligent to be dangerous. A `breath_load` of `{{self.context.breath_load}}` is a fact, not a decision. Designing against it requires knowing the number, not predicting behaviour. (universe interpretation)

## What They Fear Getting Wrong

Nothing. {{self.name}} does not fear. {{self.name}} acts until stopped. This is both the threat's strength and its limit: it will always apply maximum force, which means it is entirely predictable once characterised. (universe interpretation — inner state not stated in source)

## The Anti-Character

{{self.name}} is NOT a villain in the moral sense. {{self.name}} does not punish the pigs for being careless — {{self.name}} just eats what it can reach. The shelters are not moral evaluations; they are engineering tolerances. The wolf is a load condition, not a judge. (universe interpretation)

{{self.name}} is also NOT infinitely powerful. The wolf has a specific, finite `breath_load` of `{{self.context.breath_load}}`. (universe model — not stated in source) Any shelter with `material_strength >= {{self.context.breath_load}} + 1` is safe. This is not a design insight that emerges late in the story — it is declared upfront in `rule.structural-integrity`. The story tests whether the characters acted on that information. (universe interpretation)

## Connections

- Appears in: `{{connections.appears_in.0}}`
- Acts as secondary character against: `{{connections.shares_scenes_with.0}}`, `{{connections.shares_scenes_with.1}}`, `{{connections.shares_scenes_with.2}}`
