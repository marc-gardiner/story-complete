```json
{
  "id": "character.second-pig",
  "type": "character",
  "version": "1.0",
  "status": "active",
  "owned_by": "story-team",
  "name": "Reed",
  "tags": ["three-little-pigs", "poc", "fiction", "protagonist"],
  "context": {
    "building_material": "sticks",
    "material_strength": 2,
    "disposition": "practical, moderately cautious",
    "planning_horizon": "medium — hedges against known risks, discounts unknown ones",
    "prior_wolf_experience": "none",
    "relationship_to_siblings": "middle of three, observes both extremes and finds them each partially correct"
  },
  "connections": {
    "appears_in": ["story.three-pigs-survival"],
    "shares_scenes_with": ["character.big-bad-wolf", "character.first-pig", "character.third-pig"]
  }
}
```

# Character: Reed — The Second Pig

## Who They Are

{{self.name}} is the middle pig: more careful than the first, less thorough than the third. {{self.name}} chose {{self.context.building_material}} because sticks offer more structural integrity than straw while still being reasonably fast to gather. {{self.name}} considered the risks, decided the upgrade from straw was sufficient, and stopped there.

{{self.name}} is the character who does a reasonable job and is still surprised when reasonable isn't enough.

## What They Want

A shelter that's meaningfully better than {{connections.shares_scenes_with.0}}'s, built without the obsessive investment of {{connections.shares_scenes_with.2}}'s approach. {{self.name}} wants to have made the smart trade-off. The validation {{self.name}} seeks is "you were right to be more careful" — not "you were right to be maximally careful."

## What Frustrates Them

Being told that their measured caution wasn't enough. {{self.name}} made a trade-off deliberately, and discovering that the trade-off was wrong is more unsettling than discovering there was a threat. The threat is manageable. Being wrong about the right response to the threat is harder to sit with.

## How They Think

{{self.name}} risk-adjusts, but only against known threats. A wolf breathing hard enough to blow down sticks was not on {{self.name}}'s threat model. {{self.name}} thought in ranges — straw is clearly too little, brick is clearly excessive — and placed themselves in the comfortable middle.

## What They Fear Getting Wrong

Discovering that the reasonable option was also the wrong option. {{self.name}} can accept failing at something they didn't try. {{self.name}} cannot as easily accept failing at something they did think about and address — imperfectly.

## The Anti-Character

{{self.name}} is NOT the straight-man to {{connections.shares_scenes_with.0}}'s comedic failure. {{self.name}}'s failure is its own tragedy, distinct from the first pig's. {{self.name}} took precautions. Those precautions were insufficient. That's a different story.

{{self.name}} is also NOT a coward. When the first pig arrives seeking refuge, {{self.name}} lets them in without hesitation. {{self.name}} is genuinely generous — their shelter is just structurally unable to back that generosity up.

## Connections

- Appears in: `{{connections.appears_in.0}}`
- Shares scenes with: `{{connections.shares_scenes_with.0}}`, `{{connections.shares_scenes_with.1}}`, `{{connections.shares_scenes_with.2}}`
