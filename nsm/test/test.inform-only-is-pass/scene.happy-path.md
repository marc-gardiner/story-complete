```json
{
  "id": "scene.happy-path",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "test",
  "primary_character": "character.test-character",
  "location": "location.test-location",
  "object": "object.test-object",
  "scene_type": ["threshold", "resolution"],
  "coverage_role": "happy-path",
  "preconditions": [
    { "condition": "the character has reached the interaction" }
  ],
  "world_change": [
    {
      "id": "interaction-confirmed",
      "outcome_type": "signal",
      "sets": { "interaction": "complete" }
    }
  ],
  "connections": {
    "follows_from": [],
    "leads_to": [],
    "rules_in_effect": ["rule.test-rule"]
  }
}
```

# Scene: Happy Path

The success path. Present so the story satisfies INVEST V.

Carries `scene_type: ["threshold", "resolution"]` because this one-interaction
journey both begins and completes here — BR-I10 and BR-I11 require a story to
name each. Its outcome is `outcome_type: signal` so the `core-journey` story
satisfies `propp.acquisition-outcome-required`: the character is told the
interaction completed, which is something they can act on.

## Setup

Test fixture — not evaluated for prose quality.

## The Interaction

Test fixture — not evaluated for prose quality.

## Expected Outcomes

- The interaction completes. `severity: blocking`

## When It Goes Wrong

See `scene.adversarial`.

## World Change

Signals the character that the interaction completed; sets `interaction` to `complete`.

## Connections

Terminal scene.
