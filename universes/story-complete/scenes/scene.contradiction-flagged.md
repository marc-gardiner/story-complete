```json
{
  "id": "scene.contradiction-flagged",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "story-complete-team",
  "primary_character": "character.spec-author",
  "location": "location.validation-pipeline",
  "object": "object.nsm-validator",
  "scene_type": [
    "threshold",
    "standard",
    "adversarial"
  ],
  "pass_threshold": 0.8,
  "prominence": "major",
  "preconditions": [
    "at least one node has been authored and committed to the universe (scene.node-authored outcome: node-authored)",
    "at least one scene in the universe has a connections.contradicts entry"
  ],
  "character_state": {
    "emotional": "stunned",
    "expectation": "The validator would find structural or reference errors, not a semantic contradiction",
    "fear": "The contradiction reveals a fundamental design disagreement that will require significant rework"
  },
  "character_state_after": {
    "emotional": "powerful",
    "shift": "The contradiction is named and visible \u2014 it is no longer a latent design disagreement but an explicit problem with a clear path to resolution"
  },
  "world_change": [
    {
      "id": "contradiction-detected",
      "description": "The validator has identified at least one unresolved contradicts connection and reported it; the specific scenes and conflicting outcomes are named in the output",
      "outcome_type": "state-change"
    }
  ],
  "tags": [
    "story-complete",
    "product-governance",
    "adversarial"
  ],
  "expected_outcomes": [
    {
      "id": "scene.contradiction-flagged/o1",
      "outcome": "**The validator names both scenes involved in the contradiction** \u2014 not just the scene that declares the `contradicts` edge but the scene it points to."
    },
    {
      "id": "scene.contradiction-flagged/o2",
      "outcome": "**The failure is reported at the correct severity for the genre** \u2014 product-spec genre: blocking; contract genre: warning."
    },
    {
      "id": "scene.contradiction-flagged/o3",
      "outcome": "**The validator does not proceed to Pass 4 when Pass 3 has blocking failures** \u2014 the pipeline is ordered; a blocking Pass 3 failure skips Pass 4."
    },
    {
      "id": "scene.contradiction-flagged/o4",
      "outcome": "**The output is specific enough to identify the design decision that must be made** \u2014 the failure reason describes the conflict, not just the syntax error."
    }
  ],
  "connections": {
    "leads_to": [
      "scene.contradiction-resolved"
    ],
    "contrasts_with": [
      "scene.pass3-passed"
    ],
    "rules_in_effect": [
      "rule.contradiction-must-resolve",
      "rule.determinism-boundary"
    ]
  }
}
```

# Scene: Contradiction Flagged

## Setup

{{character.name}} has authored a universe that includes two scenes with conflicting expected outcomes. In the product-spec genre, `contradicts_unresolved` is a blocking failure: Pass 3 will not allow the universe to proceed until the contradiction is resolved.

The contradiction may have been intentional — the author declared the `contradicts` connection to make a known design disagreement visible. Or it may be the validator surfacing an implicit conflict the author did not know existed: two scenes that share an object and declare outcomes that cannot both be true.

Either way, the validator runs and the contradiction is now named.

## The Interaction

Pass 3 traverses the `contradicts` graph. For every `contradicts` edge, it checks whether both endpoint scenes have a documented resolution (a non-empty `resolution_note` field on each endpoint, or the edge has been removed following a design decision). A blank, whitespace-only or `null` note does not count, and a note on only one endpoint does not count. If either endpoint lacks one, the contradiction is unresolved.

In a product-spec genre universe, an unresolved contradiction is blocking. The validator reports:

```
--- Pass 3: Semantic Graph ---
   [BLOCK]  scene.feature-x  [connections.contradicts[0]]
            scene.feature-x contradicts scene.feature-y — contradiction is unresolved; 
            both scenes must be reviewed; one must be corrected or a design decision 
            must be documented and both scenes updated before either can merge
Pass 3: FAIL
```

The output names both scenes. {{character.name}} reads the failure. They understand what is in conflict. The contradiction is now explicit — which is strictly better than implicit.

## Expected Outcomes

- **The validator names both scenes involved in the contradiction** — not just the scene that declares the `contradicts` edge but the scene it points to.
- **The failure is reported at the correct severity for the genre** — product-spec genre: blocking; contract genre: warning.
- **The validator does not proceed to Pass 4 when Pass 3 has blocking failures** — the pipeline is ordered; a blocking Pass 3 failure skips Pass 4.
- **The output is specific enough to identify the design decision that must be made** — the failure reason describes the conflict, not just the syntax error.

## When It Goes Wrong

**The contradiction is between features that are separately owned.** Scene A is owned by one team; scene B is owned by another. The contradiction is a cross-team design disagreement that the spec made explicit for the first time. The validator correctly blocks. The resolution requires a conversation, not just a file edit. This is the system working as designed.

**The author does not understand why the scenes contradict.** The contradiction message names the scenes but the author does not understand what about their expected outcomes conflicts. The prose in both scenes is vague enough that the conflict is structural (both declare the same object outcome with different values) but not narratively obvious. {{character.name}} returns to both scene files to read the prose carefully before attempting resolution.

## World Change

After this scene, the contradiction is visible and documented in the validator output. The `contradiction-detected` outcome is produced. The spec-author has an explicit problem statement and a path to resolution.

## Connections

This scene leads to `scene.contradiction-resolved`. It contrasts with `scene.pass3-passed` — the same character and location and validator, but a different outcome from the same Pass 3 run.
