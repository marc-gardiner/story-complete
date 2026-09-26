```json
{
  "id": "scene.test-adversarial-explain",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "test-harness",
  "tags": ["test-corpus"],
  "primary_character": "character.test-character",
  "location": "location.test-location",
  "object": "object.test-object",
  "coverage_role": "adversarial",
  "world_change": [
    {
      "id": "signal-explained",
      "outcome_type": "explanation",
      "description": "The signal is explained back to the user"
    }
  ]
}
```

# Scene: Test Adversarial/Explanation

Adversarial-coverage scene declaring an explanation outcome, paired with
scene.test-signal's signal outcome. Present purely to keep the fixture clean of
the unrelated INVEST-T and signal-reaction-symmetry warnings that a
single-scene story would otherwise also trigger — this fixture is about B3c
(propp.acquisition-outcome-required) only.

Test fixture — not evaluated for prose quality.

## Setup

Test fixture — not evaluated for prose quality.

## The Interaction

Test fixture — not evaluated for prose quality.

## Expected Outcomes

- The signal is explained.

## When It Goes Wrong

N/A — minimal fixture.

## World Change

- `signal-explained` (explanation): the signal is explained back to the user.
