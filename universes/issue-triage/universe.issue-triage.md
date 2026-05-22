```json
{
  "id": "universe.issue-triage",
  "type": "universe",
  "version": "1.0",
  "status": "active",
  "genre": "maintenance-service",
  "universe_role": "test-fixture",
  "owned_by": "issue-triage",
  "tags": ["issue-triage", "maintenance-service"],
  "assertions": [
    {
      "id": "assert.reproduction-scenes-reference-reproduction-required",
      "type": "all_reference",
      "description": "Both the reproduction-attempt and close scenes must reference rule.reproduction-required — it is the physics that determines which closure outcome is legal.",
      "subjects": [
        "scene.reproduction-attempt",
        "scene.issue-resolved",
        "scene.cannot-reproduce-closed"
      ],
      "field": "connections.rules_in_effect",
      "target": "rule.reproduction-required"
    },
    {
      "id": "assert.severity-assessment-declares-critical-flagged",
      "type": "outcome_exists",
      "description": "scene.severity-assessment must declare the critical-flagged outcome — it is the branching signal for the escalation path.",
      "subject": "scene.severity-assessment",
      "outcome": "critical-flagged"
    },
    {
      "id": "assert.severity-assessment-declares-standard-priority-set",
      "type": "outcome_exists",
      "description": "scene.severity-assessment must declare the standard-priority-set outcome — it is the branching signal for the standard investigation path.",
      "subject": "scene.severity-assessment",
      "outcome": "standard-priority-set"
    },
    {
      "id": "assert.reproduction-attempt-declares-reproduced",
      "type": "outcome_exists",
      "description": "scene.reproduction-attempt must declare the reproduced outcome — it gates entry into the fix-and-resolve path.",
      "subject": "scene.reproduction-attempt",
      "outcome": "reproduced"
    },
    {
      "id": "assert.reproduction-attempt-declares-cannot-reproduce",
      "type": "outcome_exists",
      "description": "scene.reproduction-attempt must declare the cannot-reproduce outcome — it gates entry into the cannot-reproduce-closed path.",
      "subject": "scene.reproduction-attempt",
      "outcome": "cannot-reproduce"
    },
    {
      "id": "assert.resolved-and-cannot-reproduce-are-mutually-exclusive",
      "type": "mutual_exclusion",
      "description": "scene.issue-resolved and scene.cannot-reproduce-closed must never appear in the same story — they are mutually exclusive terminal outcomes.",
      "nodes": [
        "scene.issue-resolved",
        "scene.cannot-reproduce-closed"
      ]
    }
  ]
}
```

# Universe: Issue Triage

Issue Triage is a software maintenance universe modelling the `maintenance-service` genre profile. It follows a support engineer from the moment they claim an unassigned issue report through severity classification, reproduction attempt, and one of two terminal outcomes: resolved (fix confirmed) or cannot-reproduce (closed honestly without a fix).

This universe exercises three key `maintenance-service` behaviours:

- **`branching_outcomes_required: blocking`** — every diagnostic branch point declares ≥2 world_change outcomes. `scene.severity-assessment` produces `critical-flagged` or `standard-priority-set`. `scene.reproduction-attempt` produces `reproduced` or `cannot-reproduce`. Neither scene may declare only one outcome.
- **`adversarial_scene_required: blocking`** — each core story must include a failure-mode scene. The cannot-reproduce path is the adversarial arm of every story that includes `scene.reproduction-attempt`.
- **`coherence_model: continuous`** — service history accumulates. An issue cannot be closed as resolved if reproduction was never achieved; the outcome of the reproduction scene is a hard precondition for the resolution scene.

## Invariants

**Reproduction gates closure outcome.** `rule.reproduction-required` encodes the physics: a `resolved` closure requires a prior `reproduced` outcome; a `cannot-reproduce` closure requires a prior `cannot-reproduce` outcome. Any scene that closes an issue must reference this rule — removing it breaks the causal chain that prevents false resolutions.

**Severity must be declared before investigation.** `rule.severity-classification` gates all investigation work. No scene in the investigation workspace is reachable without the severity assessment scene having produced an outcome first.

**The branching outcomes are mandatory and exclusive.** `scene.severity-assessment` must always declare both `critical-flagged` and `standard-priority-set`. `scene.reproduction-attempt` must always declare both `reproduced` and `cannot-reproduce`. These outcomes are the typed precondition sources for downstream scenes — removing either collapses the graph. The two terminal closure scenes (`scene.issue-resolved`, `scene.cannot-reproduce-closed`) are mutually exclusive and must never appear in the same story.
