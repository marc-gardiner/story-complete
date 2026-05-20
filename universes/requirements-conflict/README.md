# Requirements Conflict — Narrative State Machine Universe

## Overview

This universe models a product governance workflow in which a Product Manager authors two requirements that are in direct conflict, then evaluates a design proposal against the approved requirements set. It is a purpose-built validation universe for the `contract` genre profile.

The universe exercises two specific NSM validator behaviours:

1. **`contradicts`-as-warning** — In the `contract` genre, scenes connected by `contradicts` without a `resolution_note` fire a Pass 3 warning rather than a blocking error. Conflicting requirements are legal/governance risk signals requiring human resolution, not hard design errors. Both conflicting scene pairs in this universe carry intentional unresolved `contradicts` edges.

2. **Breach scene requirement** — The `contract` genre sets `adversarial_scene_required: blocking`. Both stories satisfy this with a scene representing the conflict or violation outcome (`scene.completeness-req-conflict-flagged`, `scene.freshness-breach-detected`).

## Canonical Source

Original design — no external source material. This universe is a purpose-built test fixture for the Scale and Genre Testing Program (ROADMAP Goal 3).

## Current Status

**Phase:** 3 — Full Scene Coverage (Complete)  
**Nodes Authored:** 14

- Characters: 1 (`character.product-manager`)
- Locations: 2 (`location.requirements-backlog`, `location.design-review-board`)
- Objects: 2 (`object.requirements-registry`, `object.design-proposal`)
- Rules: 2 (`rule.requirement-non-contradiction`, `rule.nfr-precedence`)
- Stories: 2 (`story.requirements-conflict-detection`, `story.design-validation`)
- Scenes: 6 (3 per story — threshold, standard/resolution, resolution)

**Validator status:** Pass 1 ✅ Pass 2 ✅ Pass 3 ⚠ (intentional) Pass 3L2 ✅

The Pass 3 warnings are intentional: both `contradicts` pairs are unresolved by design to demonstrate the `contract` genre override.

## Design Notes

### The Conflict

The performance NFR asserts: *"the system must respond to any recommendation query within 500ms at p95."* The completeness requirement asserts: *"the system must consider all historical user activity when generating recommendations."* These are mutually exclusive given current system performance characteristics — exhaustive history processing cannot complete within 500ms. The conflict is not a PM error; it is an emergent property of combining two legitimate stakeholder needs.

The universe models the value of detecting this contradiction at authoring time (before any engineering effort is invested), not at design review.

### The Breach

After the conflict is resolved (the completeness requirement is scoped to 90 days of history), a design is submitted: a pre-computed cache rebuilt every 24 hours. The cache satisfies the latency NFR (45ms p95). It violates the completeness NFR — user activity from the most recent 24-hour window is excluded, and recent activity is the most predictive signal. The NFR checker catches this because `rule.nfr-precedence` takes precedence over design decisions that otherwise appear to satisfy requirements.

### `scene_type` Convention

Scene nodes in this universe use a two-label list form for `scene_type`. The first label is the structural role (`threshold`, `standard`, `resolution`); the second is the INVEST classification label (`happy-path` or `adversarial`) used by the Pass 3 INVEST checks. This list form is explicitly supported by the validator's `_get_scene_types` helper and is not a schema violation.

| Scene | Structural type | INVEST label |
|---|---|---|
| `scene.requirement-drafting` | `threshold` | — |
| `scene.performance-req-approved` | `standard` | `happy-path` |
| `scene.completeness-req-conflict-flagged` | `resolution` | `adversarial` |
| `scene.design-proposal-submitted` | `threshold` | — |
| `scene.design-accepted` | `resolution` | `happy-path` |
| `scene.freshness-breach-detected` | `resolution` | `adversarial` |

### `contradicts` Pairs

| Scene A | Scene B | What they disagree on |
|---|---|---|
| `scene.performance-req-approved` | `scene.completeness-req-conflict-flagged` | Whether both requirements can coexist in the approved set |
| `scene.design-accepted` | `scene.freshness-breach-detected` | Whether the submitted design satisfies the completeness NFR |

Both pairs are intentionally unresolved — they represent the spec conflict itself, not a governance failure.

## File Structure

```
universes/requirements-conflict/
├── README.md (this file)
├── universe.requirements-conflict.md (active)
├── characters/
│   └── character.product-manager.md (active)
├── locations/
│   ├── location.requirements-backlog.md (active)
│   └── location.design-review-board.md (active)
├── objects/
│   ├── object.requirements-registry.md (active)
│   └── object.design-proposal.md (active)
├── rules/
│   ├── rule.requirement-non-contradiction.md (active)
│   └── rule.nfr-precedence.md (active)
├── stories/
│   ├── story.requirements-conflict-detection.md (active)
│   └── story.design-validation.md (active)
└── scenes/
    ├── scene.requirement-drafting.md (active, threshold)
    ├── scene.performance-req-approved.md (active, standard + happy-path)
    ├── scene.completeness-req-conflict-flagged.md (active, resolution + adversarial)
    ├── scene.design-proposal-submitted.md (active, threshold)
    ├── scene.design-accepted.md (active, resolution + happy-path)
    └── scene.freshness-breach-detected.md (active, resolution + adversarial)
```

## How To Navigate This Universe

**For Stakeholders:** Read the two story nodes. Each summarises a complete governance journey end-to-end without requiring scene-level detail.

**For Designers:** Read `rule.requirement-non-contradiction` and `rule.nfr-precedence` first — these are the physics of this world. Then read the two stories to understand how the rules govern both the conflict detection and the breach detection paths.

**For Evaluators/Testers:** The scenes are the fixtures. Start with `## Setup` to understand inputs, `## Expected Outcomes` for assertions, and `## When It Goes Wrong` for adversarial cases.

**For Validator Developers:** This universe is the canonical test case for `contradicts_unresolved: warning` under the `contract` genre profile. Any change to how the validator handles `contradicts` severity should be verified against this universe first.

---

**Universe Created:** 2026-05-20  
**Phase 3 Completed:** 2026-05-20  
**Validator:** Pass 1 ✅ Pass 2 ✅ Pass 3 ⚠ (intentional) Pass 3L2 ✅
