```json
{
  "id": "scene.adversarial",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "test",
  "primary_character": "character.test-character",
  "location": "location.test-location",
  "object": "object.test-object",
  "scene_type": "adversarial",
  "coverage_role": "adversarial",
  "preconditions": [
    { "condition": "the character has reached the interaction" }
  ],
  "world_change": [
    {
      "id": "interaction-refused",
      "outcome_type": "explanation",
      "sets": { "refusal": "reported" }
    }
  ],
  "connections": {
    "follows_from": [],
    "leads_to": [],
    "rules_in_effect": ["rule.test-rule"]
  }
}
```

# Scene: Adversarial

The failure path. Present so the story satisfies INVEST T and the object
satisfies BR-I6 — without it this fixture would carry warnings, and a
fixture about informs not colouring the result must not have warnings
colouring it instead.

## Setup

Test fixture — not evaluated for prose quality.

## The Interaction

Test fixture — not evaluated for prose quality.

## Expected Outcomes

- The interaction is refused and the refusal is reported. `severity: blocking`

## When It Goes Wrong

N/A — this is the adversarial case.

## World Change

Explains the refusal; sets `refusal` to `reported`.

Two deliberate choices here. `outcome_type: explanation` pairs with the
`signal` outcome in `scene.happy-path` — an unpaired signal is a
`cov.signal-reaction-symmetry` warning. And `refusal` is deliberately a
different key from the `interaction` key that scene sets: two scenes writing
different values to the same key with no `contradicts` edge is a BR-I18
warning.

## Connections

Terminal scene.
