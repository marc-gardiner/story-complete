# Setup Instructions — Career Compass Governance System

## Overview

This document covers how to initialize, validate, and maintain the
specification constellation using Claude Code on your local machine.

---

## Prerequisites

- Claude Code installed and authenticated
- Node.js 20+ (for the graph validator CLI, when built)
- A Git repository for version control of YAML source files
- A text editor with YAML syntax support (VS Code recommended)

---

## Step 1 — Repository Initialization

Create the following directory structure at the root of your project:

```bash
mkdir -p governance/meta
mkdir -p governance/personas
mkdir -p governance/prds
mkdir -p governance/nfrs
mkdir -p governance/evals/behavioral
mkdir -p governance/evals/functional
mkdir -p governance/evals/integration
mkdir -p governance/evals/adversarial
mkdir -p governance/evals/nfr
mkdir -p governance/modules
mkdir -p governance/fixtures
```

Copy all files from this skeleton into `governance/` maintaining
the directory structure.

---

## Step 2 — Claude Code Project Setup

Create a `CLAUDE.md` file at the root of your repository. This is
Claude Code's project memory — it persists context across sessions.

```markdown
# Career Compass — Claude Code Project Context

## Governance System
All specification files live in /governance.
Node taxonomy and schemas are defined in /governance/meta.
Never modify meta schemas without updating meta.scalability-constraints.yaml.

## SOLID Rubric
Every PRD must pass the five-check rubric in meta.solid-rubric.yaml
before being considered review-ready.

## Determinism Boundary
Do not add Claude API calls to the graph parser or schema validator.
Reasoning modules are registered in meta.reasoning-modules.yaml.
New reasoning modules require a PR with a named eval covering their output.

## Eval Nodes
Evals are linked nodes. Never embed acceptance criteria as prose inside
a PRD. If an assertion exists, it belongs in an eval node with an ID.

## File Naming
All files follow the pattern: {prefix}.{kebab-case-name}.yaml
Example: prd.job-matching.yaml, eval.career-clarity.yaml

## Graph Integrity
Run graph validation before any review session.
All linked_prds, eval_ref, and applies_to fields must resolve.
Circular dependencies are a blocking error.
```

---

## Step 3 — Claude Code Session Workflow

### Starting a spec authoring session

Open Claude Code in your governance directory and use prompts like:

```
Read the meta schemas in /governance/meta and help me author a new
PRD for [capability]. Validate it against the SOLID rubric before
presenting it.
```

```
Check all eval_ref fields in /governance/prds and identify any PRDs
with missing or unresolved eval coverage.
```

```
Review prd.job-matching.yaml against meta.solid-rubric.yaml and
report which principles pass and which need remediation.
```

### Running graph integrity checks

Until the CLI validator is built, use Claude Code directly:

```
Read all YAML files in /governance and verify:
1. All linked_prds references resolve to existing prd. files
2. All eval_ref references resolve to existing eval. files
3. All applies_to references in nfr files resolve
4. No node has a circular dependency chain
5. Every prd. file has at least one eval_ref
Report failures with the node ID and the broken reference.
```

### Authoring a new PRD

```
Using meta.graph-schema.yaml and meta.solid-rubric.yaml as constraints,
help me draft a new micro-PRD for [capability]. Ask me clarifying
questions to ensure Single Responsibility before writing the file.
```

---

## Step 4 — Review Session Workflow

### Pre-review checklist (run before every review meeting)

Ask Claude Code:

```
Run a full graph integrity check on /governance.
Then for each prd. file, assess SOLID compliance using
meta.solid-rubric.yaml and flag any principle with status: fail.
Produce a review-ready summary grouped by: blocking issues,
warnings, and clean nodes.
```

### Reviewing a specific PRD

```
I need to review prd.skills-gap-analysis.yaml. Show me:
1. Its SOLID assessment
2. All eval nodes that cover it
3. All NFRs that apply to it
4. Any linked PRDs that depend on it
5. What breaks if this PRD changes
```

---

## Step 5 — Versioning and Change Control

### Git conventions

```
feat(prd): add prd.career-path-exploration.yaml
fix(eval): update eval.career-clarity threshold to 0.80
refactor(meta): extract base behavioral eval schema
risk(meta): log graph-link-resolution O(n²) threshold concern
```

### When to update meta.scalability-constraints.yaml

Update this file whenever:
- A new experimental pattern is introduced
- A known risk threshold is reached or validated
- A mitigation is proven or disproven
- The constellation exceeds 20 nodes (triggers scheduled review)

---

## Step 6 — Visualizer Setup (future state)

The visualizer is planned as a Claude-powered artifact. When available:

1. Open the visualizer artifact in Claude.ai or embed it locally
2. Point it at your `/governance` directory export (JSON graph)
3. Use Claude Code to generate the JSON graph:

```
Read all YAML files in /governance and produce a single
graph.json file with nodes and edges suitable for D3 visualization.
Include SOLID status, eval coverage count, and NFR applicability
for each node.
```

---

## Troubleshooting

### "linked_prds reference does not resolve"
The target PRD file does not exist yet. Either create it or remove
the reference. Dangling references are a blocking graph error.

### "PRD fails Single Responsibility"
The PRD likely covers more than one capability. Split it. Use the
`depends_on` field to link the resulting sibling PRDs.

### "No eval coverage for this PRD"
Add an `eval_ref` pointing to an existing eval node, or author a
new eval node first, then reference it.

### "Circular dependency detected"
A → B → A chains are not permitted. Introduce an abstraction node
that both depend on, or invert one of the dependencies.

---

## Maintenance Schedule

| Trigger | Action |
|---|---|
| Any new PRD merged | Run SOLID check, verify eval coverage |
| Constellation exceeds 20 nodes | Review meta.scalability-constraints.yaml |
| Sprint boundary | NFR eval re-validation |
| Any meta schema change | Full graph integrity re-check |
| Reasoning module prompt updated | Increment module version, log in meta.reasoning-modules.yaml |
