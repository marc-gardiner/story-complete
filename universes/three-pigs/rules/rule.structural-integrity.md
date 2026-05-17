```json
{
  "id": "rule.structural-integrity",
  "type": "rule",
  "version": "1.0",
  "status": "active",
  "owned_by": "story-team",
  "tags": ["three-little-pigs", "poc", "fiction", "physics"],
  "category": "physics",
  "assertion": "A shelter withstands an applied load if and only if shelter.material_strength > load.breath_load. If material_strength <= breath_load, structural_status transitions to collapsed.",
  "applies_to": ["object.shelter"],
  "review_frequency": "on-world-change",
  "actant_roles": {
    "story.three-pigs-survival": "Helper"
  },
  "thresholds": {
    "wolf_breath_load": 3,
    "straw_strength": 1,
    "stick_strength": 2,
    "brick_strength": 5,
    "safe_margin": 2
  }
}
```

# Rule: Structural Integrity

## The World Physics

In this story-world, the relationship between load and resistance is deterministic. A shelter with `material_strength <= {{self.thresholds.wolf_breath_load}}` will collapse under the wolf's breath. A shelter with `material_strength > {{self.thresholds.wolf_breath_load}}` will hold.

**Full assertion:** `{{self.assertion}}`

This is not a probability. It is not a distribution. It is a binary world rule: the physics of this story-world are simple by design. The structural outcome of any scene involving the wolf and a shelter can be computed entirely from two values:

| Shelter | `material_strength` | Outcome |
|---|---|---|
| Straw house | `{{self.thresholds.straw_strength}}` | Collapses (`{{self.thresholds.straw_strength}}` ≤ `{{self.thresholds.wolf_breath_load}}`) |
| Stick house | `{{self.thresholds.stick_strength}}` | Collapses (`{{self.thresholds.stick_strength}}` ≤ `{{self.thresholds.wolf_breath_load}}`) |
| Brick house | `{{self.thresholds.brick_strength}}` | Holds (`{{self.thresholds.brick_strength}}` > `{{self.thresholds.wolf_breath_load}}`) |

The safety margin at the brick house is `{{self.thresholds.brick_strength}} - {{self.thresholds.wolf_breath_load}} = {{self.thresholds.safe_margin}}`. This is not waste — it is the third pig's proof that they were not just right, but right by enough.

## Why This Rule Exists as a Node

The structural integrity rule is the axis around which all three `contrasts_with` scenes rotate. Without a named rule, the scenes appear to have three different plots. With the rule declared as a first-class node, the scenes are revealed as three test runs of the same assertion under three different input conditions.

Every scene that exercises `object.shelter` implicitly invokes this rule. Declaring it explicitly allows the integrity checker to verify that every shelter scene acknowledges the rule and that no shelter scene claims an outcome inconsistent with it.

## When the Rule Is Violated

The rule is violated if any scene declares a shelter outcome inconsistent with the assertion. Specifically:
- A scene claiming a straw or stick house held against the wolf contradicts this rule
- A scene claiming a brick house collapsed under the wolf contradicts this rule

Either contradiction is a blocking error. The story-world cannot contain both the rule and its violation.

## Applies To

This rule governs: `{{self.applies_to.0}}`

Reviewed: `{{self.review_frequency}}` — when the story-world's physical constants change (e.g., if a variant story introduces a wolf with different breath capacity, a new rule node must be declared, not this one amended).
