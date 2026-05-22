# Story Complete — Self-Model Universe

## Overview

Story Complete modelled with Story Complete. This universe is the canonical self-description of the product — the NSM authoring and validation system specified as a Narrative State Machine universe. It is simultaneously the tool's spec and its own test: any capability change that is not reflected here is a documentation failure.

This is the most demanding universe in the corpus. It cannot be a snapshot of the product as it was; it must be current with the product as it is.

## Canonical Source

The Story Complete product itself. No external source material. Source of truth: the codebase, `docs/ROADMAP.md`, and `docs/PRINCIPLES.md`. Node content must stay synchronized with shipped capability.

## Current Status

**Phase:** 3 — Full Scene Coverage (complete)
**Nodes Authored:** 37

| Type | Count | Active | Draft | Stub |
|---|---|---|---|---|
| Characters | 2 | 2 | — | — |
| Locations | 4 | 4 | — | — |
| Objects | 8 | 8 | — | — |
| Rules | 4 | 4 | — | — |
| Scenes | 17 | 17 | — | — |
| Stories | 8 | 8 | — | — |

**Validator status:** Pass 1 ✅ Pass 2 ✅ Pass 3 ⚠ (INVEST I, SPIDR I inform) Pass 3L2 ✅

Pass 3 warnings are INVEST I and SPIDR I informational notices — stories with `follows_from` chains are expected in a sequential product workflow. No blocking failures.

## Design Notes

### The Self-Model Contract

> Any change to the Story Complete product that adds a new capability, changes an existing outcome, or modifies a validation rule must be reflected in this universe and must re-pass all four validation passes before the change can merge. The spec and the product are the same thing. Drift between them is immediately visible.

This contract is enforced by the `universe.story-complete.md` assertions block, which machine-checks four load-bearing invariants on every validation run.

### Story Graph

```
story.spec-authoring ──► story.validation-driven-iteration ──► story.ai-assisted-authoring
                                                           ──► story.plugin-assisted-authoring

story.delivery-export ──► story.export-and-consume ──► story.stakeholder-handoff

story.contradiction-resolution  (standalone)
```

### Three-Surface Coverage

The eight stories cover all three product surfaces:

| Surface | Stories |
|---|---|
| Author | `story.spec-authoring`, `story.ai-assisted-authoring`, `story.plugin-assisted-authoring`, `story.contradiction-resolution` |
| Validate | `story.validation-driven-iteration` |
| Export | `story.delivery-export`, `story.export-and-consume`, `story.stakeholder-handoff` |

### Key Invariants

Four universe-level assertions machine-check the load-bearing contracts on every run — see `universe.story-complete.md` for details.

## File Structure

```
universes/story-complete/
├── README.md (this file)
├── universe.story-complete.md (active)
├── characters/
│   ├── character.engineering-lead.md (active)
│   └── character.spec-author.md (active)
├── locations/
│   ├── location.authoring-environment.md (active)
│   ├── location.review-session.md (active)
│   ├── location.serialized-output.md (active)
│   └── location.validation-pipeline.md (active)
├── objects/
│   ├── object.authoring-context.md (active)
│   ├── object.execution-connectors.md (active)
│   ├── object.llm-authoring-layer.md (active)
│   ├── object.node-schema.md (active)
│   ├── object.nsm-validator.md (active)
│   ├── object.obsidian-plugin.md (active)
│   ├── object.serialized-universe.md (active)
│   └── object.universe-graph.md (active)
├── rules/
│   ├── rule.contradiction-must-resolve.md (active)
│   ├── rule.determinism-boundary.md (active)
│   ├── rule.graph-flatness.md (active)
│   └── rule.scene-as-fixture.md (active)
├── stories/
│   ├── story.spec-authoring.md (active)
│   ├── story.validation-driven-iteration.md (active)
│   ├── story.ai-assisted-authoring.md (active)
│   ├── story.plugin-assisted-authoring.md (active)
│   ├── story.delivery-export.md (active)
│   ├── story.export-and-consume.md (active)
│   ├── story.stakeholder-handoff.md (active)
│   └── story.contradiction-resolution.md (active)
└── scenes/
    ├── scene.schema-consulted.md (active)
    ├── scene.node-authored.md (active)
    ├── scene.node-drafted-with-ai.md (active)
    ├── scene.spec-validated-in-obsidian.md (active)
    ├── scene.pass1-passed.md (active)
    ├── scene.pass2-passed.md (active)
    ├── scene.pass3-passed.md (active)
    ├── scene.universe-fixture-passes.md (active)
    ├── scene.ai-context-injected.md (active)
    ├── scene.authoring-context-exported.md (active)
    ├── scene.contradiction-flagged.md (active)
    ├── scene.contradiction-resolved.md (active)
    ├── scene.gherkin-exported.md (active)
    ├── scene.narrative-reviewed.md (active)
    ├── scene.summary-extracted.md (active)
    ├── scene.architecture-brief-generated.md (active)
    └── scene.universe-serialized.md (active)
```

## How To Navigate This Universe

**For contributors:** Read `story.spec-authoring` first — it is the entry point to the product's authoring workflow and demonstrates the canonical scene format. Then read `story.validation-driven-iteration` for the validation workflow.

**For self-model maintenance:** After any capability change, run `python nsm/validate.py --universe story-complete`. Failing assertions indicate drift between the product and its spec. Fix the spec node to match the current capability, then re-run until all passes are green.

**For evaluators:** The four assertions in `universe.story-complete.md` are the quickest invariant check. If Pass 3L2 fails, the self-model has drifted.

---

**Universe Created:** Phase 1  
**Last Updated:** 2026-05-22  
**Phase Status:** 3 of 3 — Complete
