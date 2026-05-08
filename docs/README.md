# Career Compass — Specification Constellation

## What This Is

A micro-PRD governance system applying SOLID principles and composable eval nodes
to product specification. Every requirement, persona, eval, and non-functional
constraint is a first-class graph node with explicit dependencies.

## Why It Exists

Spec-driven AI engineering fails when:
- Documentation is reviewed inconsistently or not at all
- Acceptance criteria drift across documents
- Non-functional requirements are footnotes, not contracts
- Nobody knows the blast radius of a spec change

This constellation solves those problems by making the specification graph
queryable, testable, and visualizable.

---

## Node Taxonomy

| Prefix | Type | Description |
|---|---|---|
| `persona.` | Persona | A defined user archetype. Single source of truth. |
| `prd.` | Feature PRD | One capability or decision boundary. |
| `nfr.` | Non-Functional Requirement | Performance, security, accessibility, reliability constraints. |
| `eval.` | Eval Node | A composable fitness contract. Linked, not embedded. |
| `module.` | Reasoning Module | Bounded LLM call with versioned prompt. |
| `meta.` | Meta / System | The governance system's own requirements. |

---

## Directory Structure

```
/governance
  README.md                          ← this file
  SETUP.md                           ← setup instructions
  ROADMAP.md                         ← implementation roadmap

  /meta
    meta.graph-schema.yaml           ← node type definitions
    meta.solid-rubric.yaml           ← PRD unit test definitions
    meta.eval-schema.yaml            ← eval node schema
    meta.nfr-schema.yaml             ← NFR node schema
    meta.scalability-constraints.yaml ← honest risk tracking
    meta.reasoning-modules.yaml      ← bounded LLM call registry

  /personas
    persona.returning-student.yaml
    persona.career-changer.yaml
    persona.recent-graduate.yaml

  /prds
    prd.job-matching.yaml
    prd.skills-gap-analysis.yaml
    prd.career-path-exploration.yaml
    prd.onboarding.yaml

  /nfrs
    nfr.response-latency.yaml
    nfr.accessibility.yaml
    nfr.data-privacy.yaml
    nfr.reliability.yaml

  /evals
    /behavioral
      eval.career-clarity.yaml
      eval.persona-baseline.yaml
    /functional
      eval.job-match-ranking.yaml
      eval.skills-gap-accuracy.yaml
    /integration
      eval.matching-plus-explanation.yaml
    /adversarial
      eval.edge-case-sparse-profile.yaml
    /nfr
      eval.latency-benchmark.yaml
      eval.accessibility-wcag.yaml
```

---

## SOLID Assessment — Quick Reference

Every PRD must pass all five checks before merging:

| Principle | PRD Question |
|---|---|
| **S** — Single Responsibility | Does this PRD specify exactly one capability? |
| **O** — Open/Closed | Can stories be added without modifying the core contract? |
| **L** — Liskov Substitution | Could two teams build independently and produce substitutable results? |
| **I** — Interface Segregation | Do linked personas only depend on relevant sections? |
| **D** — Dependency Inversion | Do all dependencies reference node IDs, not implementation details? |

---

## Determinism Boundary

```
DETERMINISTIC (never calls Claude)     REASONING (bounded Claude calls)
──────────────────────────────────     ──────────────────────────────────
YAML parsing                           SOLID assessment
Graph link resolution                  Eval adequacy judgment
Coverage gap detection                 Conflict explanation
Schema validation                      Natural language summaries
Eval threshold pass/fail               Adversarial case generation
Diff computation
NFR assertion evaluation
```

---

## Key Design Decisions

1. **Evals are linked nodes, not embedded sections** — composable across PRDs
2. **NFRs link to feature PRDs, not the reverse** — NFRs govern features
3. **Meta PRDs are first-class** — the system tracks its own risks honestly
4. **Reasoning modules are versioned** — prompts are graph citizens
5. **SOLID checks have deterministic pre-checks** — Claude only runs on ambiguous cases

---

## Graph Integrity Rules

- No circular dependencies
- Every `linked_prds` reference must resolve to an existing node
- Every PRD must have at least one `eval_ref`
- Every NFR must declare `applies_to` at least one PRD
- Every persona must have at least one behavioral eval
- `owned_by` is required on all non-meta nodes
