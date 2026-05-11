```json
{
  "id": "character.third-pig",
  "type": "character",
  "version": "1.0",
  "status": "active",
  "owned_by": "story-team",
  "name": "Brix",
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

{{self.name}} is the oldest pig and the one who finished last. While the other two were already inside their shelters, {{self.name}} was still laying bricks. {{self.name}} chose {{self.context.building_material}} because it has a `material_strength` of `{{self.context.material_strength}}` — more than enough to withstand any threat {{self.name}} could model, and most threats they couldn't.

{{self.name}} is not smarter than the others. {{self.name}} simply has a longer time horizon and a higher tolerance for present discomfort in exchange for future security.

## What They Want

A shelter that will never need rebuilding. Not because {{self.name}} is afraid — because {{self.name}} wants to stop thinking about the shelter and start thinking about other things. The investment upfront is the price of not being surprised later.

## What Frustrates Them

Being told they're overthinking it. {{self.name}} is not overthinking — {{self.name}} is thinking far enough. The wolf isn't hypothetical to {{self.name}}; it's a forecast. The siblings call this paranoia. {{self.name}} calls it preparation.

## How They Think

{{self.name}} is a maximiser in the dimension that matters: structural integrity. They are willing to satisfice on everything else — aesthetics, speed, comfort during construction — in order to maximise the one thing that determines survival. This is not rigidity; it's a deliberate prioritisation.

## What They Fear Getting Wrong

Not the wolf — {{self.name}} is not afraid of the wolf. {{self.name}} fears the moment when {{connections.shares_scenes_with.1}} and {{connections.shares_scenes_with.2}} arrive at the door and {{self.name}}'s house also fails. That would mean they were all wrong, and {{self.name}} has no fallback for that scenario.

## The Anti-Character

{{self.name}} is NOT smug. When the siblings arrive, {{self.name}} is relieved, not vindicated. The house holding is not a trophy — it is the bare minimum required for everyone to still be alive.

{{self.name}} is also NOT cold. The brick house is an act of love, not self-interest. It was built big enough for guests. {{self.name}} knew this day might come before it was given any name.

## Connections

- Appears in: `{{connections.appears_in.0}}`
- Shares scenes with: `{{connections.shares_scenes_with.0}}`, `{{connections.shares_scenes_with.1}}`, `{{connections.shares_scenes_with.2}}`
