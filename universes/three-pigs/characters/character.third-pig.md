```json
{
  "id": "character.third-pig",
  "type": "character",
  "version": "1.0",
  "status": "active",
  "owned_by": "story-team",
  "name": "Brix",
  "aliases": [],
  "family_relationships": "sibling of character.first-pig and character.second-pig",
  "true_identity": "none",
  "backstory_source": "The Three Little Pigs, traditional folk tale — no individual backstory given; the third pig is introduced as one of three siblings building their own shelters",
  "motivation_source": "The Three Little Pigs, traditional folk tale — motivation derived from choice of bricks (the most durable material) and from the act of inviting siblings to shelter if theirs fail; name 'Brix' and full psychological profile are universe interpretations, not stated in source",
  "tags": ["three-little-pigs", "poc", "fiction", "protagonist"],
  "context": {
    "building_material": "brick",
    "material_strength": 5,
    "disposition": "deliberate, long-horizon planner",
    "planning_horizon": "long — optimises for worst-case, accepts short-term cost",
    "prior_wolf_experience": "none, but has thought hard about threats that haven't arrived",
    "relationship_to_siblings": "oldest of three, protective, occasionally insufferable about being right"
  },
  "connections": {
    "appears_in": ["story.three-pigs-survival"],
    "shares_scenes_with": ["character.big-bad-wolf", "character.first-pig", "character.second-pig"]
  }
}
```

# Character: Brix — The Third Pig

## Who They Are

{{self.name}} is the oldest pig and the one who finished last. (universe interpretation — birth order and construction sequence not stated in source; the third pig builds with bricks (The Three Little Pigs, traditional folk tale)) While the other two were already inside their shelters, {{self.name}} was still laying bricks. (universe interpretation — implied by brick being the most labour-intensive material) {{self.name}} chose {{self.context.building_material}} because it has a `material_strength` of `{{self.context.material_strength}}` — more than enough to withstand any threat {{self.name}} could model, and most threats they couldn't. (universe model for the numeric value — not stated in source; the brick house holding is stated in source (The Three Little Pigs, traditional folk tale))

{{self.name}} is not smarter than the others. {{self.name}} simply has a longer time horizon and a higher tolerance for present discomfort in exchange for future security. (universe interpretation — comparative reasoning not stated in source)

## What They Want

A shelter that will never need rebuilding. Not because {{self.name}} is afraid — because {{self.name}} wants to stop thinking about the shelter and start thinking about other things. The investment upfront is the price of not being surprised later. (universe interpretation — inner motivation not stated in source)

## What Frustrates Them

Being told they're overthinking it. {{self.name}} is not overthinking — {{self.name}} is thinking far enough. The wolf isn't hypothetical to {{self.name}}; it's a forecast. The siblings call this paranoia. {{self.name}} calls it preparation. (universe interpretation — inner state and sibling dynamic not stated in source)

## How They Think

{{self.name}} is a maximiser in the dimension that matters: structural integrity. They are willing to satisfice on everything else — aesthetics, speed, comfort during construction — in order to maximise the one thing that determines survival. This is not rigidity; it's a deliberate prioritisation. (universe interpretation — inner reasoning not stated in source)

## What They Fear Getting Wrong

Not the wolf — {{self.name}} is not afraid of the wolf. {{self.name}} fears the moment when {{connections.shares_scenes_with.1}} and {{connections.shares_scenes_with.2}} arrive at the door and {{self.name}}'s house also fails. (universe interpretation — inner fear not stated in source; the siblings do arrive at the brick house (The Three Little Pigs, traditional folk tale)) That would mean they were all wrong, and {{self.name}} has no fallback for that scenario. (universe interpretation)

## The Anti-Character

{{self.name}} is NOT smug. When the siblings arrive, {{self.name}} is relieved, not vindicated. (universe interpretation — emotional state at resolution not described in source) The house holding is not a trophy — it is the bare minimum required for everyone to still be alive. (universe interpretation)

{{self.name}} is also NOT cold. The brick house is an act of love, not self-interest. It was built big enough for guests. (universe interpretation — the fact that the siblings shelter there is in the source (The Three Little Pigs, traditional folk tale); the pre-built capacity as deliberate act is universe interpretation) {{self.name}} knew this day might come before it was given any name. (universe interpretation)

## Connections

- Appears in: `{{connections.appears_in.0}}`
- Shares scenes with: `{{connections.shares_scenes_with.0}}`, `{{connections.shares_scenes_with.1}}`, `{{connections.shares_scenes_with.2}}`
