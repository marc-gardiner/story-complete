# Issue Triage — Narrative State Machine Universe

## Overview

This universe models a software issue triage workflow — the process of receiving, classifying, reproducing, and resolving (or closing) bug reports. It is a purpose-built validation universe for the `maintenance-service` genre profile.

The universe exercises three specific NSM validator behaviours:

1. **`branching_outcomes_required: blocking`** — every diagnostic branch point must declare ≥2 `world_change` outcomes. `scene.severity-assessment` produces `critical-flagged` or `standard-priority-set`. `scene.reproduction-attempt` produces `reproduced` or `cannot-reproduce`. Neither scene may declare only one outcome — the graph collapses if a branch path is missing.

2. **`adversarial_scene_required: blocking`** — every story must include a failure-mode scene. Both stories satisfy this: `story.issue-triage-journey` includes `scene.severity-assessment` (which carries the adversarial label), and `story.cannot-reproduce-journey` is itself the adversarial arm.

3. **Continuous coherence** — service history accumulates. An issue cannot be closed resolved if reproduction was never achieved; the outcome of `scene.reproduction-attempt` is a hard precondition for both terminal closure scenes.

## Canonical Source

Original design — no external source material. Purpose-built test fixture for the Scale and Genre Testing Program (ROADMAP Goal 3).

## Current Status

**Phase:** 3 — Full Scene Coverage (Complete)  
**Nodes Authored:** 16

- Characters: 2 (`character.support-engineer`, `character.issue-reporter`)
- Locations: 3 (`location.issue-queue`, `location.investigation-workspace`, `location.issue-closed`)
- Objects: 3 (`object.issue-classifier`, `object.reproduction-environment`, `object.resolution-tracker`)
- Rules: 2 (`rule.severity-classification`, `rule.reproduction-required`)
- Stories: 2 (`story.issue-triage-journey`, `story.cannot-reproduce-journey`)
- Scenes: 6 (see graph below)

**Validator status:** Pass 1 ✅ Pass 2 ✅ Pass 3 ⚠ (expected) Pass 3L2 ✅

The Pass 3 warning is INVEST I on `story.cannot-reproduce-journey` — it genuinely depends on `story.issue-triage-journey` and cannot run standalone.

## Design Notes

### Scene Graph

```
scene.issue-intake (threshold + happy-path)
  └─► scene.severity-assessment (standard + adversarial, branching)
        ├─[critical-flagged]──────────► [escalation — Phase 2 expansion]
        └─[standard-priority-set]──────► scene.reproduction-attempt (standard + adversarial, branching)
              ├─[reproduced]────────────► scene.fix-applied (standard)
              │                              └─► scene.issue-resolved (resolution + happy-path)
              └─[cannot-reproduce]──────► scene.cannot-reproduce-closed (resolution + adversarial)
```

### Branching Outcomes

The `maintenance-service` genre's `branching_outcomes_required: blocking` check fires on every scene with a multi-path precondition. Both branch-point scenes declare their full outcome set:

| Scene | Outcome 1 | Outcome 2 |
|---|---|---|
| `scene.severity-assessment` | `critical-flagged` | `standard-priority-set` |
| `scene.reproduction-attempt` | `reproduced` | `cannot-reproduce` |

Removing either outcome from either scene is a Pass 3 BLOCK — the typed precondition on the downstream scene becomes unsatisfiable.

### `scene_type` Convention

Scene nodes use a two-label list form for `scene_type`. The first label is the structural role (`threshold`, `standard`, `resolution`); the second is the INVEST classification label (`happy-path` or `adversarial`) used by the Pass 3 INVEST checks.

| Scene | Structural type | INVEST label |
|---|---|---|
| `scene.issue-intake` | `threshold` | `happy-path` |
| `scene.severity-assessment` | `standard` | `adversarial` |
| `scene.reproduction-attempt` | `standard` | `adversarial` |
| `scene.fix-applied` | `standard` | — |
| `scene.issue-resolved` | `resolution` | `happy-path` |
| `scene.cannot-reproduce-closed` | `resolution` | `adversarial` |

### Mutual Exclusion Assertion

`scene.issue-resolved` and `scene.cannot-reproduce-closed` are mutually exclusive terminal outcomes — a single triage journey cannot end with both. The `universe.issue-triage.md` assertions enforce this with a `mutual_exclusion` check.

## File Structure

```
universes/issue-triage/
├── README.md (this file)
├── universe.issue-triage.md (active)
├── characters/
│   ├── character.support-engineer.md (active)
│   └── character.issue-reporter.md (active)
├── locations/
│   ├── location.issue-queue.md (active)
│   ├── location.investigation-workspace.md (active)
│   └── location.issue-closed.md (active)
├── objects/
│   ├── object.issue-classifier.md (active)
│   ├── object.reproduction-environment.md (active)
│   └── object.resolution-tracker.md (active)
├── rules/
│   ├── rule.severity-classification.md (active)
│   └── rule.reproduction-required.md (active)
├── stories/
│   ├── story.issue-triage-journey.md (active, core-journey)
│   └── story.cannot-reproduce-journey.md (active, recovery)
└── scenes/
    ├── scene.issue-intake.md (active, threshold + happy-path)
    ├── scene.severity-assessment.md (active, standard + adversarial, branching)
    ├── scene.reproduction-attempt.md (active, standard + adversarial, branching)
    ├── scene.fix-applied.md (active, standard)
    ├── scene.issue-resolved.md (active, resolution + happy-path)
    └── scene.cannot-reproduce-closed.md (active, resolution + adversarial)
```

## How To Navigate This Universe

**For Stakeholders:** Read the two story nodes. `story.issue-triage-journey` is the happy path; `story.cannot-reproduce-journey` is the honest-closure path.

**For Designers:** Read `rule.severity-classification` and `rule.reproduction-required` first — these are the physics. Then read the scene graph above to understand how the branch points determine which terminal outcome is reachable.

**For Evaluators/Testers:** The scenes are the fixtures. `## Setup` → inputs. `## Expected Outcomes` → assertions. `## When It Goes Wrong` → adversarial cases. The two branch-point scenes (`scene.severity-assessment`, `scene.reproduction-attempt`) are the highest-value eval targets.

**For Validator Developers:** This universe is the canonical test case for `branching_outcomes_required: blocking` under the `maintenance-service` genre profile. Any change to how the validator handles multi-outcome branch scenes should be verified against this universe first.

---

**Universe Created:** 2026-05-20  
**Phase 3 Completed:** 2026-05-20  
**Validator:** Pass 1 ✅ Pass 2 ✅ Pass 3 ⚠ (expected) Pass 3L2 ✅
