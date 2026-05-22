# Career Compass — Narrative State Machine Universe

## Overview

Career Compass is an AI-powered career guidance product modelled as a Narrative State Machine. It is the primary universe for Story Complete — the largest, most complex, and the canonical reference implementation of the `product-spec` genre profile.

The central character is a career returner who paused her career for caregiving and is now navigating re-entry. The product's core value is that it sees her specific history — the caregiving gap, the clinical records certificate, the target she has declared — and surfaces the matching jobs that account for it, with explanations that tell her *why*, not just *what*.

## Canonical Source

Original design. No external source material. Career Compass is an original product concept built specifically as the Story Complete reference implementation.

## Current Status

**Phase:** 3 — Full Scene Coverage (in progress)
**Nodes Authored:** 46

| Type | Count | Active | Draft | Stub |
|---|---|---|---|---|
| Characters | 1 | 1 | — | — |
| Locations | 6 | 2 | 4 | — |
| Objects | 3 | 1 | 2 | — |
| Rules | 2 | 1 | 1 | — |
| Scenes | 18 | 1 | 17 | — |
| Stories | 7 | — | 7 | — |

**Validator status:** Pass 1 ✅ Pass 2 ✅ Pass 3 ⚠ (INVEST I, SPIDR I inform) Pass 3L2 ✅

Pass 1 and Pass 2 are clean — all stubs have been promoted to draft. Pass 3 warnings are INVEST I (follows_from chains are expected for dependent stories) and SPIDR I (informational interface dependency notices). No blocking failures.

## Design Notes

### The Character

`character.returning-student` is a career changer returning after a caregiving gap. She has a dental hygiene background, a clinical records certificate she completed during the gap, and a clear target role. She arrives at Career Compass with calibrated skepticism: she has used job boards before and been shown she does not exist in their matching model. The product's job is to demonstrate that it sees what she actually brought, not a generic profile for career changers.

This character was chosen because she stress-tests every system assumption. A simple candidate (recent grad, linear career, obvious match) validates nothing interesting. A career returner with a gap, a pivot, and a declared target makes every matching, explanation, and recommendation decision meaningful.

### Story Graph

```
story.account-creation (draft)
  └─► story.job-search-journey (draft) ──── core journey; all other stories branch from here
        ├─► story.return-visit-job-search (draft)
        ├─► story.applying-to-a-match (draft)
        ├─► story.skills-gap-exploration (draft)
        └─► story.career-path-exploration (draft)

story.sparse-profile-journey (draft) ──── contrasts_with job-search-journey; same character, sparse profile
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

- All 7 stories are now at `draft` status — promote to `active` as individual story-level authoring is completed and reviewed
- `location.match-explanation-panel`, `location.no-results`, `location.saved-jobs`, `location.search-refinement` — draft; author when the scenes that use them are promoted to active
- `object.job-matching`, `object.match-explanation` — draft; promote to active when their scenes reach active status
- `rule.response-latency` — draft; promote to active when all dependent stories are validated end-to-end
- New adversarial scenes (`scene.registration-abandoned`, `scene.application-link-broken`, `scene.generic-explanation`, `scene.return-visit-stale-results`) are draft; wire into object.connections.scenes when objects are promoted to active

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
│   ├── story.account-creation.md (draft)
│   ├── story.sparse-profile-journey.md (draft)
│   ├── story.return-visit-job-search.md (draft)
│   ├── story.applying-to-a-match.md (draft)
│   ├── story.skills-gap-exploration.md (draft)
│   └── story.career-path-exploration.md (draft)
└── scenes/
    ├── scene.profile-completion.md (active)
    ├── scene.first-match-encounter.md (draft)
    ├── scene.match-explanation-review.md (draft)
    ├── scene.saving-a-result.md (draft)
    ├── scene.minimal-profile-submission.md (draft)
    ├── scene.sparse-profile-first-match.md (draft)
    ├── scene.profile-improvement-prompt.md (draft)
    ├── scene.account-discovery.md (draft)
    ├── scene.registration.md (draft)
    ├── scene.email-verification.md (draft)
    ├── scene.initial-landing.md (draft)
    ├── scene.application-action.md (draft)
    ├── scene.return-visit-search.md (draft)
    ├── scene.career-path-discovery.md (draft)
    ├── scene.registration-abandoned.md (draft, adversarial)
    ├── scene.application-link-broken.md (draft, adversarial)
    ├── scene.generic-explanation.md (draft, adversarial)
    └── scene.return-visit-stale-results.md (draft, adversarial)
```

## How To Navigate This Universe

**For Stakeholders:** Read `story.job-search-journey` for the core user journey end-to-end. It contains the emotional arc and success criteria at the story level without requiring scene-level detail.

**For Designers:** Start with `character.returning-student` — know who you are designing for before reading scenes. Then read `rule.response-latency` and `rule.data-privacy` for the physics. Then read the anchor scenes in story order.

**For Evaluators/Testers:** `scene.profile-completion` and `scene.first-match-encounter` are the two highest-priority eval targets — they are the entry gate and the core moment of value respectively. `scene.sparse-profile-first-match` is the adversarial counterpart to `scene.first-match-encounter`.

---

**Universe Created:** Phase 0 (initial Story Complete implementation)  
**Phase 1 Completed:** Phase 0  
**Last Updated:** 2026-05-22  
**Phase Status:** 3 of 3 — Full Scene Coverage (in progress — all stubs promoted to draft)
