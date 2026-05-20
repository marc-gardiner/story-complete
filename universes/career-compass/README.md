# Career Compass — Narrative State Machine Universe

## Overview

Career Compass is an AI-powered career guidance product modelled as a Narrative State Machine. It is the primary universe for Story Complete — the largest, most complex, and the canonical reference implementation of the `product-spec` genre profile.

The central character is a career returner who paused her career for caregiving and is now navigating re-entry. The product's core value is that it sees her specific history — the caregiving gap, the clinical records certificate, the target she has declared — and surfaces the matching jobs that account for it, with explanations that tell her *why*, not just *what*.

## Canonical Source

Original design. No external source material. Career Compass is an original product concept built specifically as the Story Complete reference implementation.

## Current Status

**Phase:** 2 — Story Arcs and Anchor Scenes (in progress)  
**Nodes Authored:** 30

| Type | Count | Active | Draft | Stub |
|---|---|---|---|---|
| Characters | 1 | 1 | — | — |
| Locations | 6 | 2 | 4 | — |
| Objects | 3 | 1 | 2 | — |
| Rules | 2 | 1 | 1 | — |
| Scenes | 11 | 1 | 6 | 4 |
| Stories | 7 | — | 1 | 6 |

**Validator status:** Pass 1 ⚠ (stubs) Pass 2 ⚠ (stubs in stories) Pass 3 ⚠ (SPIDR I inform) Pass 3L2 ✅

Pass 1 and Pass 2 warnings are all stub-status notices — expected for a universe in active development. Pass 3 produces one SPIDR I inform on `story.job-search-journey` (interface dependency on `object.onboarding`). No blocking failures.

## Design Notes

### The Character

`character.returning-student` is a career changer returning after a caregiving gap. She has a dental hygiene background, a clinical records certificate she completed during the gap, and a clear target role. She arrives at Career Compass with calibrated skepticism: she has used job boards before and been shown she does not exist in their matching model. The product's job is to demonstrate that it sees what she actually brought, not a generic profile for career changers.

This character was chosen because she stress-tests every system assumption. A simple candidate (recent grad, linear career, obvious match) validates nothing interesting. A career returner with a gap, a pivot, and a declared target makes every matching, explanation, and recommendation decision meaningful.

### Story Graph

```
story.account-creation (stub)
  └─► story.job-search-journey (draft) ──── core journey; all other stories branch from here
        ├─► story.return-visit-job-search (stub)
        ├─► story.applying-to-a-match (stub)
        ├─► story.skills-gap-exploration (stub)
        └─► story.career-path-exploration (stub)

story.sparse-profile-journey (stub) ──── contrasts_with job-search-journey; same character, sparse profile
```

### Anchor Scenes (active/draft)

| Scene | Status | Role |
|---|---|---|
| `scene.profile-completion` | active | Character submits a complete profile; gates job matching |
| `scene.first-match-encounter` | draft | First ranked results list — the core moment of value |
| `scene.match-explanation-review` | draft | Character reads why a result ranked first |
| `scene.saving-a-result` | draft | Character saves a job for later action |
| `scene.minimal-profile-submission` | draft | Character submits a sparse profile |
| `scene.sparse-profile-first-match` | draft | First results under a sparse profile — contrasts with `scene.first-match-encounter` |
| `scene.profile-improvement-prompt` | draft | System prompts the character to improve her profile |

### Key Invariants (from `universe.career-compass.md`)

**Latency rule covers all matching scenes.** `rule.response-latency` must appear in `rules_in_effect` for every scene exercising `object.job-matching`. The matching interaction is the product's core moment of value; its performance contract is not optional.

**Match entry scenes are mutually exclusive.** `scene.first-match-encounter` and `scene.sparse-profile-first-match` are alternative entry points into job matching — determined by profile completeness. No story may contain both. A story that includes both has confused two distinct user states.

**Onboarding declares its canonical gate.** `object.onboarding` must always declare the `profile_saved` outcome. Every downstream story entry condition depends on it. If this outcome is removed or renamed, all downstream typed preconditions silently break.

### Open Items (health backlog)

- `story.job-search-journey` foreshadows 5 stub stories and 2 scenes — stubs are in place; promote to draft when authoring begins
- `location.match-explanation-panel`, `location.no-results`, `location.saved-jobs`, `location.search-refinement` — draft; author when the scenes that use them are promoted to active
- `object.job-matching`, `object.match-explanation` — draft; promote to active when their scenes reach active status
- `rule.response-latency` — draft; promote to active and backfill `actant_roles` for all stories that reference it

## File Structure

```
universes/career-compass/
├── README.md (this file)
├── universe.career-compass.md (active)
├── characters/
│   └── character.returning-student.md (active)
├── locations/
│   ├── location.job-results-page.md (active)
│   ├── location.profile-setup.md (active)
│   ├── location.match-explanation-panel.md (draft)
│   ├── location.no-results.md (draft)
│   ├── location.saved-jobs.md (draft)
│   └── location.search-refinement.md (draft)
├── objects/
│   ├── object.onboarding.md (active)
│   ├── object.job-matching.md (draft)
│   └── object.match-explanation.md (draft)
├── rules/
│   ├── rule.data-privacy.md (active)
│   └── rule.response-latency.md (draft)
├── stories/
│   ├── story.job-search-journey.md (draft — core journey)
│   ├── story.account-creation.md (stub)
│   ├── story.sparse-profile-journey.md (stub)
│   ├── story.return-visit-job-search.md (stub)
│   ├── story.applying-to-a-match.md (stub)
│   ├── story.skills-gap-exploration.md (stub)
│   └── story.career-path-exploration.md (stub)
└── scenes/
    ├── scene.profile-completion.md (active)
    ├── scene.first-match-encounter.md (draft)
    ├── scene.match-explanation-review.md (draft)
    ├── scene.saving-a-result.md (draft)
    ├── scene.minimal-profile-submission.md (draft)
    ├── scene.sparse-profile-first-match.md (draft)
    ├── scene.profile-improvement-prompt.md (draft)
    ├── scene.account-discovery.md (stub)
    ├── scene.email-verification.md (stub)
    ├── scene.initial-landing.md (stub)
    └── scene.registration.md (stub)
```

## How To Navigate This Universe

**For Stakeholders:** Read `story.job-search-journey` for the core user journey end-to-end. It contains the emotional arc and success criteria at the story level without requiring scene-level detail.

**For Designers:** Start with `character.returning-student` — know who you are designing for before reading scenes. Then read `rule.response-latency` and `rule.data-privacy` for the physics. Then read the anchor scenes in story order.

**For Evaluators/Testers:** `scene.profile-completion` and `scene.first-match-encounter` are the two highest-priority eval targets — they are the entry gate and the core moment of value respectively. `scene.sparse-profile-first-match` is the adversarial counterpart to `scene.first-match-encounter`.

---

**Universe Created:** Phase 0 (initial Story Complete implementation)  
**Phase 1 Completed:** Phase 0  
**Last Updated:** 2026-05-20  
**Phase Status:** 2 of 3 — Story Arcs and Anchor Scenes (in progress)
