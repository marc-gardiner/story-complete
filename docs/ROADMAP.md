# Implementation Roadmap — Career Compass Governance System

## Guiding Principle

Each phase delivers a usable increment of both the governance system
and the Career Compass product. Governance infrastructure and product
specification grow together — neither outruns the other.

---

## Phase 0 — Foundation (Current State)
*Governance skeleton established. No product code yet.*

### Governance deliverables
- [x] Meta schema files (graph, SOLID rubric, eval, NFR, reasoning modules)
- [x] Directory structure and CLAUDE.md project memory
- [x] Setup and workflow documentation
- [x] Node taxonomy defined

### Open questions to resolve before Phase 1
- What is the Career Compass walking skeleton? (Minimum valuable interaction)
- Which persona is the primary design target for v1?
- What does "career clarity" mean in measurable terms?
- What data sources does job matching depend on?

---

## Phase 1 — Persona and Core Eval Foundation
*Define who Career Compass serves before specifying what it builds.*

### Governance deliverables
- [ ] `persona.returning-student.yaml` — primary v1 persona
- [ ] `persona.recent-graduate.yaml` — secondary persona
- [ ] `persona.career-changer.yaml` — tertiary persona
- [ ] `eval.persona-baseline.yaml` — shared behavioral base eval
- [ ] `eval.career-clarity.yaml` — primary success signal
- [ ] `nfr.data-privacy.yaml` — governs all persona data handling
- [ ] SOLID validation of all persona files

### Product outcomes unlocked
- Design and research can begin with grounded personas
- All future PRDs have a persona to link to
- "Career clarity" is defined before any feature is specced

### Success criteria
- Every persona has a behavioral eval that a human reviewer can
  assess without reading the YAML
- `eval.career-clarity` has a measurable threshold, not prose

---

## Phase 2 — Walking Skeleton PRDs
*Specify the thinnest end-to-end Career Compass experience.*

### Governance deliverables
- [ ] `prd.onboarding.yaml` — profile creation, sparse data handling
- [ ] `prd.job-matching.yaml` — core matching capability
- [ ] `prd.match-explanation.yaml` — why this job was surfaced
- [ ] `eval.job-match-ranking.yaml` — functional eval for matching
- [ ] `eval.edge-case-sparse-profile.yaml` — adversarial eval
- [ ] `eval.matching-plus-explanation.yaml` — integration eval
- [ ] `nfr.response-latency.yaml` — p95 latency contract
- [ ] `nfr.accessibility.yaml` — WCAG 2.1 AA baseline
- [ ] SOLID validation of all PRDs
- [ ] Graph integrity check — all links resolve

### Product outcomes unlocked
- Engineering can build the walking skeleton end-to-end
- QA has executable eval contracts, not prose test cases
- Accessibility is a contract from day one, not a retrofit

### Success criteria
- A developer can implement `prd.job-matching.yaml` without
  asking a clarifying question (LSP compliance test)
- All three PRDs pass SOLID assessment
- Integration eval covers the onboarding → matching → explanation path

---

## Phase 3 — Skills and Gap Analysis
*Deepen the career guidance capability.*

### Governance deliverables
- [ ] `prd.skills-gap-analysis.yaml`
- [ ] `prd.learning-recommendations.yaml`
- [ ] `eval.skills-gap-accuracy.yaml`
- [ ] `eval.recommendation-relevance.yaml`
- [ ] `nfr.reliability.yaml` — uptime and graceful degradation
- [ ] `module.skills-extraction.yaml` — reasoning module for
      extracting skills from unstructured resume text
- [ ] Update `meta.scalability-constraints.yaml` with findings
      from Phase 2 graph growth

### Product outcomes unlocked
- Career Compass can tell a user not just what jobs fit,
  but what's standing between them and those jobs
- Learning pathway recommendations become specifiable

### Reasoning module introduction
`module.skills-extraction` is the first bounded LLM call in the
product graph. Its introduction requires:
- A versioned prompt registered in `meta.reasoning-modules.yaml`
- An eval covering its output quality
- A deterministic fallback behavior defined for failure cases

### Success criteria
- Skills gap analysis is independently implementable from job matching
- Reasoning module has an eval with a measurable threshold
- NFR for reliability covers the reasoning module's failure modes

---

## Phase 4 — Career Path Exploration
*Longitudinal career guidance, not just point-in-time matching.*

### Governance deliverables
- [ ] `prd.career-path-exploration.yaml`
- [ ] `prd.saved-opportunities.yaml`
- [ ] `prd.progress-tracking.yaml`
- [ ] `eval.longitudinal-engagement.yaml` — behavioral eval across sessions
- [ ] `eval.path-coherence.yaml` — do recommended paths make sense together?
- [ ] `nfr.data-retention.yaml` — governs session and progress persistence
- [ ] Graph integrity check — constellation likely at 20+ nodes by here

### Product outcomes unlocked
- Career Compass becomes a companion, not a single query tool
- Users can track movement toward career goals over time

### Scalability checkpoint
At 20+ nodes, run the scheduled review from `meta.scalability-constraints.yaml`:
- Are SOLID checks still completing in acceptable time?
- Are graph integrity checks still deterministic?
- Are there eval nodes that have never been referenced?
- Are any PRDs orphaned (no persona, no eval, no NFR)?

### Success criteria
- Longitudinal eval covers at least two distinct sessions
- Data retention NFR is explicitly linked to progress tracking PRD
- No orphaned nodes in the constellation

---

## Phase 5 — Visualizer and Review Infrastructure
*Make the constellation reviewable at scale.*

### Governance deliverables
- [ ] `meta.visualizer.yaml` — PRD for the visualizer itself
- [ ] Graph JSON export script (Claude Code authoring)
- [ ] Visualizer artifact (Claude-powered, D3 rendering)
- [ ] SOLID health panel in visualizer
- [ ] Eval coverage panel in visualizer
- [ ] Diff view between PRD versions

### Product outcomes unlocked
- Stakeholder reviews become triage, not reading
- Blast radius of any spec change is visible in one click
- Eval coverage gaps surface automatically before sprint planning

### Why Phase 5, not Phase 1
The visualizer is infrastructure for review sustainability at scale.
Building it before the constellation has real nodes optimizes for
a problem that doesn't exist yet. Phase 5 timing means the visualizer
is designed against actual graph complexity, not imagined complexity.

### Success criteria
- A non-engineer stakeholder can review a PRD without reading YAML
- SOLID failures are visually distinguishable from passing nodes
- The visualizer's own PRD passes SOLID assessment

---

## Phase 6 — Adversarial and Edge Case Coverage
*Honest assessment of where Career Compass fails.*

### Governance deliverables
- [ ] `eval.edge-case-sparse-profile.yaml` (promote from Phase 2 stub)
- [ ] `eval.edge-case-career-pivot.yaml`
- [ ] `eval.edge-case-no-degree.yaml`
- [ ] `eval.edge-case-multilingual-resume.yaml`
- [ ] `module.adversarial-case-generation.yaml` — reasoning module
      for generating novel edge cases from persona descriptions
- [ ] Update all feature PRDs with adversarial eval refs

### Product outcomes unlocked
- Career Compass has documented failure modes, not hidden ones
- Adversarial evals become regression tests for model updates
- Edge case personas (non-traditional backgrounds) are first-class

### Success criteria
- Every feature PRD has at least one adversarial eval reference
- Adversarial eval thresholds are explicitly lower than functional
  thresholds (honest about harder cases)

---

## Ongoing — Meta System Maintenance

These are not phases but continuous responsibilities:

### After every phase
- Update `meta.scalability-constraints.yaml` with validated
  or invalidated risks
- Run full graph integrity check
- Verify all reasoning module prompts are still versioned correctly

### When experimental ideas fail
Log them in `meta.scalability-constraints.yaml` with:
- What was tried
- What threshold it failed at
- What the mitigation or replacement is
- Status: `invalidated`

This is not failure — it is the system working as designed.

---

## Risks to Watch

| Risk | Watch Signal | Current Status |
|---|---|---|
| SOLID checks slow beyond 50 PRDs | Review session > 10 min | Unvalidated |
| Graph link resolution degrades | Integrity check > 30s | Unvalidated |
| Eval nodes accumulate without coverage | Orphaned evals > 10% | Unvalidated |
| Reasoning module prompts drift | Module version mismatch | Unvalidated |
| Review fatigue returns without visualizer | Reviewers skip nodes | Monitor Phase 4 |

---

## Definition of Done — Governance System

The governance system is production-ready when:

1. Every Career Compass PRD passes SOLID assessment
2. Every PRD has at least one functional eval reference
3. Every persona has a behavioral eval
4. Every NFR has an eval reference
5. Graph integrity check passes with zero errors
6. `meta.scalability-constraints.yaml` has no `status: unvalidated`
   risks older than two sprints
7. A new team member can author a SOLID-compliant PRD using only
   CLAUDE.md and the meta schemas, without external explanation
