# Issue Triage Universe

**Genre:** `maintenance-service`
**Coherence model:** continuous
**Phase:** 1 — Node Extraction (complete)
**Schema version:** 1.4

## Source

Domain: software issue triage workflow — the process of receiving, classifying, reproducing, and resolving (or closing) bug reports.

## Purpose

This universe exercises the `maintenance-service` genre profile, specifically:
- `branching_outcomes_required: blocking` — every diagnostic branch point must declare ≥2 world_change outcomes
- `adversarial_scene_required: blocking` — every story must include a failure-mode scene
- Continuous coherence — service history accumulates; reproduction gates closure outcome

## Node Counts

| Type      | Count | Status      |
|-----------|-------|-------------|
| Characters | 2    | stub        |
| Locations  | 3    | stub        |
| Objects    | 3    | stub        |
| Rules      | 2    | stub        |
| Scenes     | 6    | stub        |
| Stories    | 2    | stub        |
| Universe   | 1    | active      |

## Graph Summary

```
scene.issue-intake (threshold)
  └─► scene.severity-assessment (standard, branching)
        ├─[critical-flagged]──────────► [escalation — Phase 2 expansion]
        └─[standard-priority-set]──────► scene.reproduction-attempt (standard, branching)
              ├─[reproduced]────────────► scene.fix-applied (standard)
              │                              └─► scene.issue-resolved (resolution)
              └─[cannot-reproduce]──────► scene.cannot-reproduce-closed (resolution)
```

## Stories

| Story | Type | Scenes |
|-------|------|--------|
| story.issue-triage-journey | core-journey | intake → severity → reproduction → fix → resolved |
| story.cannot-reproduce-journey | recovery | intake → severity → reproduction → cannot-reproduce-closed |

## Key Rules

- `rule.severity-classification` — severity label required before investigation
- `rule.reproduction-required` — closure outcome must match reproduction outcome
