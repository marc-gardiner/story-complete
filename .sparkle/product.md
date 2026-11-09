# Product Brief

> This document captures the **product and project context** for development teams.
> It ensures all agents understand the product's purpose, users, constraints, **and the project's foundation**.

## Project Foundation

- **Project Name**: story-complete (Python package `story-complete` v0.5.0, `pyproject.toml`)
- **Objectives**: A deterministic validator for "universes": product specs written as typed narrative graphs (the Narrative State Machine). The engine must stay current with its own self-model in `universes/story-complete/`. Work runs docs-first: `docs/BUSINESS-RULES.md` → self-model → `nsm/meta.*.yaml` → fixture in `nsm/test/` → code (`CLAUDE.md` § Development Workflow).
- **Scope**: In: schema (`nsm/meta.*.yaml`), validator Passes 1-4, serializer and slices, context export and the authoring guide, HTML visualizers, the local stdio MCP server, the GitHub Action merge gate (`action.yml`), the Claude Code plugin (`plugin/`), Continuity (test conformance via `eval_result` write-back). Out or retired (`docs/ROADMAP.md` § Product Direction): authoring UI, Obsidian plugin, web CMS, the hosted validation service (shelved 2026-07-22).
- **Repository Structure**: see § Repository Structure below.
- **Key Stakeholders**: one owner and maintainer (`docs/VISION.md` § The Buyer). The engine takes no outside contributions (`docs/LICENSING.md`).

## Repository Structure
- **Type**: Poly-repo
- **Workspace Tool**: None
- **Workspace Root**: N/A
- **Layout**:
  - `nsm/`: validator engine (`_pass1-4*.py`), meta schema YAML, `test/` regression fixtures
  - `tools/`: serialize, nsm_context, visualize (+radial), mcp_server, eval_writer, continuity_*, build_plugin
  - `universes/`: 8 reference universes (the folder is the node type)
  - `templates/`: spec-repo kit, consumer CLAUDE.md templates, Cowork instructions
  - `plugin/`: generated Claude Code plugin
  - `action.yml`: composite GitHub Action (merge gate)
  - `docs/`: strategy, BR catalogue, ADRs 0001-0009, runbooks, research
  - `scripts/`, `data/`: path-affects audit scripts and their JSON
  - `tests/`: pytest suite

## Product Overview

- **Name**: Story Complete. NSM (Narrative State Machine) is the internal method name.
- **Value Proposition**: "Your backlog is a list. Your product is a graph. Nobody is testing the difference." Specs become a typed graph of characters, locations, objects, scenes, stories, rules and conditions; deterministic checks validate the relationships between them (satisfiable preconditions, contradictions, reachability, coverage). The graph is an enforceable contract for AI-generated code: persuasion becomes enforcement (`CLAUDE.md`, `docs/VISION.md`).
- **Product Type**: CLI and Python library (`nsm-validate`, `nsm-context`, `nsm-serialize`, `nsm-ratify`, `nsm-rename`, `nsm-mcp`), plus a stdio MCP server, a GitHub Action and a Claude Code plugin.
- **Stage**: Early, pre-pilot (engine v0.5.0). Phases 0-3 done; Phase 4 (hosted) shelved; Phase 5 (Continuity) partly built.

## Key Functionality

- Pass 1, schema conformance against `nsm/meta.schema.yaml`
- Pass 2, reference resolution for every connection target
- Pass 3, semantic graph checks: precondition satisfiability, contradictions (merge-blocking), coverage, INVEST and SPIDR gates, narrative and telemetry checks
- Pass 4, deterministic fixture assertions declared on the universe node
- Serializer to JSON with slices (gherkin, stakeholder); context export; schema-derived authoring guide
- D3 HTML visualizers; node rename across the graph
- Test Continuity: hash-sealed `eval_result` nodes written from conformance runs
- Configurable universe root via `.story-complete.toml` (BR-G12)

## Markets Serviced

- **Primary Market**: software product and engineering orgs; stated buyer is a VP Engineering or Head of Product at a 50-200 engineer SaaS company (`docs/VISION.md`)
- **Secondary Markets**: indie developers and small teams; candidate domains include contracts, compliance, curriculum, runbooks, game campaigns
- **Geographic Focus**: not stated (English only)
- **Market Size**: [To be determined]

## Competitive Landscape

- **Direct Competitors**: GitHub Spec-Kit, Kiro (AWS), Tessl, Narrative Driven Development
- **Indirect Competitors**: Pact, ArchUnit, PRDs and Jira backlogs, SHACL/RDFS
- **Key Differentiators**: the cross-feature typed graph is the unit of validation; the Pass 1-3 core is deterministic
- **Competitive Advantages**: CI gate and plugin already shipped; moat depends on graph derivation and a stronger symbolic kernel (both open, `docs/ROADMAP.md` Goal #16)

## Key Personas

### Primary Users

| Persona | Role | Goals | Pain Points | Success Metrics |
|---------|------|-------|-------------|-----------------|
| Spec Author (`character.spec-author`) | Senior Product Manager | Author a coherent, validated universe without learning the format | Backlog has no topology; contradictions found late | Green Passes 1-3; no orphaned or unsatisfiable scenes |
| Engineering Lead (`character.engineering-lead`) | Engineering Lead | Build against the graph; prove conformance in CI | Implementation drifts; the LLM overrides the spine | Merge gate green; Continuity pass rates at or above threshold |

### Secondary Users

| Persona | Role | Goals |
|---------|------|-------|
| Buyer | VP Eng / Head of Product | Report product coherence as a health metric |
| AI agents | Claude Code, Cursor, Cowork | Consume serialized slices; get blocked when they break the spine |
| QA / reviewers | QA, stakeholders | Gherkin and stakeholder slice exports |

### Administrators/Operators

| Persona | Role | Responsibilities |
|---------|------|------------------|
| Spec-repo maintainer | Platform / DevEx | Pin engine version, configure the Action and branch protection, install hooks and plugin |
| Engine owner | Sole maintainer | Releases wheels, schema versions, the reasoning-module registry |

## User Flows

- **Primary Flow**: author or edit a node (markdown + JSON header) → a hook runs `nsm-validate` → fix blocking findings → open a PR → the Action validates in the runner and blocks on failure
- **Onboarding**: install the pinned engine wheel, copy `templates/spec-repo`, ingest an area with `/new-universe`, get Passes 1-3 green
- **Key Workflows**:
  - The 10 self-model stories in `universes/story-complete/stories/` (spec authoring, AI-assisted authoring, validation-driven iteration, contradiction resolution, export-and-consume, continuity conformance, ...)
  - Continuity loop: implementation → conformance run → `eval_result` written back → stale-hash detection

## Success Metrics & KPIs

### Business Metrics
- Conversion at the "Continuity report" moment (`docs/SALES-FUNNEL.md`); pricing TBD

### Product Metrics
- Governance adoption metrics named without baseline (`docs/ROADMAP.md` Goal #15)

### Technical Metrics
- Uptime and latency targets live in `.sparkle/quality.md`, as the `availability-slo` and
  `latency` dimensions, so each number is written once
- All fixtures pass; zero drift between self-model and engine (BR-G10, G11, G12, G18)

## Integration Points

### External Systems

| System | Purpose | Protocol | Direction |
|--------|---------|----------|-----------|
| GitHub Actions / Releases | Merge gate; pinned engine wheel download | composite action + gh CLI | Inbound |
| MCP clients (Claude Code, Cursor, Desktop) | Validate, serialize, export, rename, schema | MCP over stdio | Provided |
| Claude Code plugin marketplace | Authoring skill + `.mcp.json` | plugin | Provided |
| d3js.org CDN | Visualizer HTML loads D3 | HTTPS (browser) | Outbound |

### APIs Consumed

| API | Provider | Purpose |
|-----|----------|---------|
| None at runtime | — | Validation makes no network calls (`action.yml`) |

### APIs Provided

| API | Purpose | Consumers |
|-----|---------|-----------|
| MCP tools: `list_universes`, `validate_universe`, `serialize_universe`, `export_context`, `rename_node`, `get_schema` | Agent access to the engine (`tools/mcp_server.py`, `docs/MCP.md`) | AI coding agents |
| CLI `--format json` | Machine-readable validation report | CI, scripts |

### Data Sources

| Source | Type | Frequency |
|--------|------|-----------|
| Universe markdown files | File (git) | On every run |
| `nsm/meta.*.yaml` | File | On every run |
| Consumer test-run output | File | Continuity runs |

## Constraints & Assumptions

### Business Constraints

- Solo maintainer
- Engine licence PolyForm Internal Use 1.0.0; schema, docs and universes Apache-2.0

### Technical Constraints

- Python 3.11+ (`tomllib`); Passes 1-3 stay stdlib + PyYAML only
- No Claude API call outside a module registered in `nsm/meta.reasoning-modules.yaml` (Rule 1)
- No concrete technology named in universe nodes
- MCP is stdio-only (no auth backend)
- `.claude/hooks/protect_files.py` blocks edits to `nsm/meta.*.yaml`, `docs/PRINCIPLES.md`, `docs/BUSINESS-RULES.md` and the hooks

### Assumptions

- Users already have an authoring tool and an LLM; Story Complete validates
- LLM token cost falls on the user's agent

## Risks

| Risk | Likelihood | Impact | Mitigation |
|------|------------|--------|------------|
| Hand-authoring cost blocks adoption | High | High | Universe ingest / derived graph (Goal #16) |
| Competitor adds typed edges | Medium | High | CI gate and plugin already shipped |
| Cowork skips plugin hooks silently | High | High | PR gate is the enforcement tier |
| Pass 3 traversal cost at 100+ nodes | Medium | Medium | `nsm/meta.scalability-constraints.yaml` |

## Open Questions

- [ ] Does Pydantic or z3 break the stdlib-only constraint?
- [ ] Re-enable ratification or remove it?
- [ ] Pricing tiers

## Document History

| Date | Author | Changes |
|------|--------|---------|
| 2026-11-09 | /sparkle:ignite (brownfield explorers) | Initial creation |

## Git Configuration
- **Repository**: Yes
- **Provider**: GitHub
- **CLI Available**: gh
- **Remote URL**: https://github.com/marc-gardiner/story-complete
- **Default Branch**: main
- **Metadata Branch**: main
- **Close Strategy**: push-and-pr

## Last Refreshed

2026-11-09
