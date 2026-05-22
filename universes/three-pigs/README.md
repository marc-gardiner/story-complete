# Three Little Pigs — Narrative State Machine Universe

## Overview

The Three Little Pigs is the Story Complete POC/demo universe. It uses the well-known folk narrative to validate cross-story suppression, outcome asymmetry, and the structural integrity rule mechanics. Small enough to read in one sitting; complete enough to exercise every core validation pass.

## Canonical Source

Traditional folk tale — "The Three Little Pigs." No specific edition. The narrative is treated as public domain. All character, location, and scene nodes derive from the canonical folk version: three pig siblings build shelters of straw, sticks, and bricks; a wolf destroys the first two; the third holds.

## Current Status

**Phase:** 3 — Full Scene Coverage (complete)
**Nodes Authored:** 15

| Type | Count | Active | Draft | Stub |
|---|---|---|---|---|
| Characters | 4 | 4 | — | — |
| Locations | 4 | 4 | — | — |
| Objects | 1 | 1 | — | — |
| Rules | 1 | 1 | — | — |
| Scenes | 5 | 5 | — | — |
| Stories | 1 | 1 | — | — |

**Validator status:** Pass 1 ✅ Pass 2 ✅ Pass 3 ⚠ (SPIDR D inform) Pass 3L2 ✅

The Pass 3 SPIDR D inform on `scene.wolf-challenges-brick-house` (4 preconditions) is informational — the scene legitimately converges data from all three pig escape outcomes. No action required.

## Design Notes

### Why This Universe

Three Little Pigs was chosen as the POC universe because:
1. **Everyone knows the story** — no domain expertise required to evaluate whether the graph is correct
2. **The outcome chain is mandatory** — the escape of Pig 1 is the precondition for the Pig 2 confrontation, which is the precondition for the Pig 3 confrontation; the validator tests this chain deterministically
3. **The physics are explicit** — `rule.structural-integrity` asserts `material_strength <= breath_load → collapse`; this is the cleanest possible rule node for regression testing
4. **It is small** — 5 scenes, 1 story, 4 characters; the golden fixture for `episodic-comedy` runs in milliseconds

### Story Graph

```
story.three-pigs-survival
  scene.pigs-choose-materials
  scene.wolf-challenges-straw-house
  scene.wolf-challenges-stick-house
  scene.wolf-challenges-brick-house
  scene.aftermath-in-the-brick-house
```

### The Regression Contract

Any change to the Story Complete schema or validator that would break the Three Pigs golden fixture is a regression. The test corpus fixture `test.golden-three-pigs` runs Pass 3L2 assertions against this universe. It must pass before any PR can merge.

## File Structure

```
universes/three-pigs/
├── README.md (this file)
├── universe.three-pigs.md (active)
├── characters/
│   ├── character.big-bad-wolf.md (active)
│   ├── character.first-pig.md (active)
│   ├── character.second-pig.md (active)
│   └── character.third-pig.md (active)
├── locations/
│   ├── location.brick-house.md (active)
│   ├── location.open-field.md (active)
│   ├── location.straw-house.md (active)
│   └── location.stick-house.md (active)
├── objects/
│   └── object.shelter.md (active)
├── rules/
│   └── rule.structural-integrity.md (active)
├── stories/
│   └── story.three-pigs-survival.md (active)
└── scenes/
    ├── scene.pigs-choose-materials.md (active)
    ├── scene.wolf-challenges-straw-house.md (active)
    ├── scene.wolf-challenges-stick-house.md (active)
    ├── scene.wolf-challenges-brick-house.md (active)
    └── scene.aftermath-in-the-brick-house.md (active)
```

## How To Navigate This Universe

**For first-time Story Complete readers:** Start here. Read `story.three-pigs-survival` for the story graph structure, then follow one scene node (`scene.wolf-challenges-brick-house`) to see a fully-authored scene with preconditions, world_change, expected outcomes, and adversarial cases.

**For evaluators running the validator:** `python nsm/validate.py --universe three-pigs` — should produce Pass 1–3L2 with one SPIDR D inform and no warnings or blocks.

**For schema contributors:** Any schema change must be followed by `python nsm/validate.py --test` — the `test.golden-three-pigs` fixture is the canary for structural regressions.

---

**Universe Created:** Phase 0.5  
**Last Updated:** 2026-05-22  
**Phase Status:** 3 of 3 — Complete
