```json
{
  "id": "scene.contradiction-resolved",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "story-complete-team",
  "primary_character": "character.spec-author",
  "location": "location.authoring-environment",
  "object": "object.universe-graph",
  "scene_type": [
    "resolution",
    "happy-path"
  ],
  "pass_threshold": 0.9,
  "prominence": "major",
  "preconditions": [
    {
      "source": "scene.contradiction-flagged",
      "outcome": "contradiction-detected"
    }
  ],
  "character_state": {
    "emotional": "powerful",
    "expectation": "The design decision can be made and documented; both scenes can be updated; the contradiction can be removed cleanly",
    "fear": "The resolution will require changes to more scenes than anticipated \u2014 a cascade of precondition chain updates"
  },
  "character_state_after": {
    "emotional": "peaceful",
    "shift": "The design decision is documented; the graph is coherent; the process worked \u2014 the contradiction was caught before it could ship as an implicit conflict in the implementation"
  },
  "world_change": [
    {
      "id": "contradiction-resolved",
      "description": "The contradicting scenes have been updated: one has been corrected, or both have been updated to reflect a documented design decision; the contradicts connection has been removed; the universe passes Pass 3",
      "outcome_type": "state-change"
    }
  ],
  "tags": [
    "story-complete",
    "product-governance",
    "happy-path"
  ],
  "expected_outcomes": [
    {
      "id": "scene.contradiction-resolved/o1",
      "outcome": "**The `contradicts` connection is removed from both scenes** \u2014 a unidirectional removal is not sufficient; both endpoints must be updated."
    },
    {
      "id": "scene.contradiction-resolved/o2",
      "outcome": "**The design decision is documented in prose** \u2014 the resolution is legible to a reader who arrives at the corrected scene without knowing its history."
    },
    {
      "id": "scene.contradiction-resolved/o3",
      "outcome": "**The validator passes Pass 3 after the resolution** \u2014 the correction has not introduced a new failure."
    },
    {
      "id": "scene.contradiction-resolved/o4",
      "outcome": "**The corrected scene's expected outcomes are internally consistent** \u2014 the revision did not create a new contradiction with a third scene."
    }
  ],
  "connections": {
    "follows_from": [
      "scene.contradiction-flagged"
    ],
    "rules_in_effect": [
      "rule.contradiction-must-resolve",
      "rule.scene-as-fixture"
    ]
  }
}
```

# Scene: Contradiction Resolved

## Setup

The validator has flagged an unresolved contradiction (`scene.contradiction-flagged` outcome `contradiction-detected`). {{character.name}} is back in `location.authoring-environment`. They have read both scenes involved in the contradiction. They understand what is in conflict.

The rule is explicit: removing the `contradicts` connection without documenting a design decision is not resolution. Resolution requires a decision: which scene's outcome was wrong, what was decided, and why. The design decision is the artifact.

## The Interaction

{{character.name}} reads both scenes carefully. The contradiction is between two expected outcomes that cannot both be true. They identify the design question the contradiction represents — not a schema question, not a missing field, but a genuine product decision: which outcome is correct?

They make the decision. They document it:
- In the scene that was wrong: they update the expected outcome to reflect the decision and add a note indicating the prior incorrect expectation and the reason for the correction.
- In the other scene: they update any cross-references as needed.
- They remove the `contradicts` connection from both scenes.

If the contradiction reveals that neither scene was wrong but that a design decision was needed to choose between two valid approaches, they document the rationale in both scenes' prose before removing the connection.

The `contradicts` connection is not removed silently. The decision is the artifact. The prose in the corrected scene is the record.

The validator runs again. Pass 3 has no contradictions to report:

```
--- Pass 3: Semantic Graph ---
Pass 3: PASS
```

## Expected Outcomes

- **The `contradicts` connection is removed from both scenes** — a unidirectional removal is not sufficient; both endpoints must be updated. `severity: blocking`
- **The design decision is documented in prose** — the resolution is legible to a reader who arrives at the corrected scene without knowing its history. `severity: blocking`
- **The validator passes Pass 3 after the resolution** — the correction has not introduced a new failure. `severity: blocking`
- **The corrected scene's expected outcomes are internally consistent** — the revision did not create a new contradiction with a third scene. `severity: warning`

## When It Goes Wrong

**The resolution is deleted, not decided.** {{character.name}} removes both scenes' `contradicts` connections without updating the expected outcomes. The contradiction is still present in the expected outcomes — it is just no longer visible in the graph. The validator no longer flags it. But the conflict will emerge in implementation when both scenes' expected outcomes are treated as requirements.

**The correction cascades.** Changing one scene's expected outcome invalidates a typed precondition in a downstream scene. Pass 2 fails: the downstream scene references an outcome that no longer exists. {{character.name}} updates the downstream precondition. This is the correct behavior — the cascade is the graph showing its dependencies.

**The design decision changes scope.** Resolving the contradiction reveals that the correct answer requires changes to a third scene that was not involved in the original contradiction. The spec-author works through the cascade. This is the validator doing its job — finding the full extent of a design decision before anything is built.

## World Change

After this scene, the universe graph has no unresolved contradictions. The design decision that was implicit in the conflict is now documented explicitly in the corrected scene's prose. `contradiction-resolved` is produced.

## Connections

This scene follows from `scene.contradiction-flagged`.
