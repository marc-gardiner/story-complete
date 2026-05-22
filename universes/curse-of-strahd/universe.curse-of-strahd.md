```json
{
  "id": "universe.curse-of-strahd",
  "type": "universe",
  "version": "1.0",
  "status": "active",
  "genre": "game-campaign",
  "universe_role": "standard",
  "owned_by": "curse-of-strahd",
  "assertions": [
    {
      "id": "assert.tarokka-declares-holy-symbol",
      "type": "outcome_exists",
      "description": "The Tarokka reading must declare holy-symbol-location-known \u2014 it is the typed-precondition source for locating the holy symbol.",
      "subject": "scene.tarokka-reading",
      "outcome": "holy-symbol-location-known"
    },
    {
      "id": "assert.tarokka-declares-key-ally",
      "type": "outcome_exists",
      "description": "The Tarokka reading must declare key-ally-identified \u2014 gather-the-allies depends on it.",
      "subject": "scene.tarokka-reading",
      "outcome": "key-ally-identified"
    },
    {
      "id": "assert.artifacts-assembled-declares-all-held",
      "type": "outcome_exists",
      "description": "scene.artifacts-assembled must declare all-artifacts-held \u2014 the assault on Castle Ravenloft gates on it.",
      "subject": "scene.artifacts-assembled",
      "outcome": "all-artifacts-held"
    }
  ]
}
```

# Universe: Curse of Strahd

Curse of Strahd is a game-campaign universe modelling the Barovia gothic-horror
arc as a Narrative State Machine. It is the canonical example of CLAUDE.md
rule #7: the Tarokka reading sets world-state conditions that downstream
stories consume as typed preconditions, keeping the graph flat instead of
branching combinatorially on which artifact landed where.

## Invariants

**The Tarokka reading is the hinge of the campaign.** `scene.tarokka-reading`
must declare the artifact-location and ally outcomes. Every downstream quest
(collect-the-artifacts, gather-the-allies) gates on a `condition.*` node whose
`satisfied_by` points back to this scene. If the reading stops declaring these
outcomes, the entire mid-campaign graph orphans.

**The assault is gated on assembly.** `scene.artifacts-assembled` must declare
`all-artifacts-held`. `condition.all-artifacts-held` wraps that outcome so the
assault story does not have to reach across the collect-the-artifacts scene
chain. It is invalidated only by `scene.artifact-lost-to-strahd`.
