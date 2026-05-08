# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

---

## What This Project Is

A specification governance system for Career Compass — an AI-powered career guidance product. Specifications are YAML nodes in a directed graph. The graph is queryable, testable, and visualizable.

**Directory layout:**
- `docs/` — README.md, SETUP.md, ROADMAP.md
- `process/` — meta.\* schema and rubric files (the governance framework)
- `app/` — persona.\*, prd.\*, nfr.\*, eval.\* (Career Compass spec nodes)

---

## Non-Negotiable Rules

### 1. Determinism boundary
Never add a Claude API call outside of a registered reasoning module.
Reasoning modules are registered in `process/meta.reasoning-modules.yaml`.
The graph parser, schema validator, and integrity checker are always deterministic.

### 2. Evals are linked nodes
Never embed acceptance criteria as prose inside a PRD.
If an assertion exists, it belongs in an eval node with an ID.
PRDs reference evals by ID in their `eval_ref` field.

### 3. SOLID before merge
Every new or modified `prd.` or `nfr.` node must pass SOLID assessment before it is review-ready.
Assessment process: run all deterministic pre-checks first; only call Claude for principles where pre-checks pass. Any blocking FAIL prevents merge. See `process/meta.solid-rubric.yaml` for the full rubric.

### 4. NFRs govern PRDs, not the reverse
NFR nodes declare `applies_to` pointing at PRD node IDs.
PRD nodes do not define NFR thresholds inline.

### 5. Meta files are the source of truth for schemas
Never infer a schema from an example file.
Always read the relevant meta schema before authoring a new node.

---

## File Naming Convention

```
{prefix}.{kebab-case-name}.yaml
```

| Prefix | Type |
|---|---|
| `persona.` | Persona |
| `prd.` | Feature PRD |
| `nfr.` | Non-Functional Requirement |
| `eval.` | Eval Node |
| `module.` | Reasoning Module |
| `meta.` | Meta / System |

---

## Current Constellation Status

**Phase:** 0 — Foundation  
**Nodes:** 11 (5 meta, 1 persona, 1 prd, 1 nfr, 2 eval, 1 example)  
**Open questions:** See `app/prd.job-matching.yaml` → `open_questions`  
**Next milestone:** Phase 1 — Persona and Core Eval Foundation

---

## Common Session Tasks

### Author a new PRD
```
Read process/meta.graph-schema.yaml and process/meta.solid-rubric.yaml.
Help me author a new PRD for [capability].
Ask clarifying questions to verify Single Responsibility before drafting.
```

### Run SOLID assessment on a PRD
```
Read process/meta.solid-rubric.yaml and app/prd.[name].yaml.
Run all deterministic pre-checks first.
For any principle where pre-checks pass, run the reasoning assessment.
For any principle where pre-checks fail, mark FAIL without calling Claude.
Return a five-row table: principle | status | explanation.
```

### Run graph integrity check
```
Read all YAML files in app/ and process/ and verify:
1. All linked_prds references resolve to existing prd. files in app/
2. All eval_ref references resolve to existing eval. files in app/
3. All applies_to references in nfr files resolve
4. All persona_ref references resolve to existing persona. files in app/
5. All depends_on references resolve to existing nodes
6. No circular dependency chains exist
7. Every prd. file has at least one eval_ref
8. Every persona. file has at least one eval_ref
Report failures with node ID, field name, and broken reference.
```

### Review a PRD for a stakeholder
```
Read app/prd.[name].yaml and all nodes it references.
Produce a stakeholder-ready summary (no YAML syntax):
1. What this capability does (1-2 sentences, plain language)
2. Who it serves (persona name and one-sentence description)
3. How we know it works (eval names in plain language)
4. Review status with one-sentence reason
```

### Check eval coverage
```
Read all prd. and eval. files in app/.
For each PRD list: eval_ref count, eval types covered
(behavioral, functional, integration, adversarial), missing types.
Flag any PRD with zero adversarial eval coverage as a warning.
```

---

## Git Commit Conventions

```
feat(prd): add prd.career-path-exploration.yaml
fix(eval): update eval.career-clarity threshold to 0.80
refactor(meta): extract base behavioral eval schema
risk(meta): log graph-link-resolution O(n²) threshold concern
```

---

## Maintenance Triggers

Update `process/meta.scalability-constraints.yaml` whenever:
- A new experimental pattern is introduced
- A known risk threshold is reached or validated
- A mitigation is proven or disproven
- The constellation exceeds 20 nodes (triggers scheduled review)

Run a full graph integrity check after:
- Any new PRD is merged
- Any meta schema changes
- Any reasoning module prompt is updated (also increment `prompt_version`)

---

## What Not To Do

- Do not author a PRD without reading the meta schema first
- Do not embed data schemas inside PRDs (DIP violation)
- Do not reference "the database" or "the API" in a PRD (concrete dependency)
- Do not create an eval with a prose assertion (must be falsifiable)
- Do not set adversarial eval thresholds equal to functional thresholds
- Do not update a reasoning module prompt without incrementing `prompt_version`
- Do not create a `module.` node without a corresponding `eval_ref`
