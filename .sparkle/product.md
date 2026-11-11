# Product Brief

> This document captures the **product and project context** for development teams.
> It ensures all agents understand the product's purpose, users, constraints, **and the project's foundation**.

## Project Foundation

The engineering-facing "what is this repository."

- **Project Name**: Story Complete (package `story-complete`, v0.5.0). The underlying method is the Narrative State Machine (NSM).
- **Objectives**: Apply engineering discipline to the specification itself: schema checks, reference resolution, graph-integrity checks (precondition satisfiability, reachability, contradictions), coverage, and a CI merge gate that blocks incoherent specs before code is written.
- **Scope**: A deterministic validation engine plus the tools around it (CLI, context export, serializer, stdio MCP server, GitHub Action merge gate, Claude Code plugin). It is not an authoring tool: the Obsidian plugin, Web CMS and community plugin are retired, and the hosted SaaS tier (Phase 4) was shelved on 2026-07-22.
- **Repository Structure**: see `## Repository Structure` below.
- **Key Stakeholders**: A single owner and author. The near-term customer is one internal product and engineering team (pilot, `docs/ROADMAP.md` Goal #15).

## Repository Structure
- **Type**: Poly-repo (single Python package; no workspace tooling)
- **Workspace Tool**: None
- **Workspace Root**: N/A
- **Layout**:
  - `nsm/` — validator engine (Pass 1–4 modules, CLI, ratify, rename) and the `meta.*.yaml` schema and gate files; `nsm/test/` holds the fixture regression corpus
  - `tools/` — serializer, context export, MCP server, visualizers, continuity tooling, plugin builder
  - `universes/` — 8 reference universes (career-compass, curriculum-unit, curse-of-strahd, issue-triage, plausible, requirements-conflict, story-complete, three-pigs)
  - `templates/` — spec-repo kit (hooks + CI merge gate), CLAUDE.md and Cowork instructions
  - `plugin/` — Claude Code / Cowork plugin, built by `tools/build_plugin.py`
  - `action.yml` — composite GitHub Action, the in-runner merge gate
  - `tests/` (pytest), `docs/`, `scripts/`, `data/`

## Product Overview

- **Name**: Story Complete — "A specification system where the graph emerges from the narrative."
- **Value Proposition**: Product specs are written as narrative markdown nodes (characters, locations, objects, scenes, stories, arcs, rules, conditions). A deterministic validator checks the typed graph *between* them, so a spec that cannot tell a coherent story about how the product works fails before anyone builds it.
- **Product Type**: Python CLI and library (`nsm-validate`, `nsm-context`, `nsm-serialize`, `nsm-ratify`, `nsm-rename`, `nsm-mcp`), a local stdio MCP server, a GitHub Action, and a Claude Code plugin.
- **Stage**: Late MVP / internal pilot. Phases 0–3 complete; Phase 4 (hosted) shelved; Phase 5 (Continuity) partly built; Phase 6 (Execution Connectors) planned.

## Key Functionality

- Pass 1 — schema conformance against `nsm/meta.schema.yaml`
- Pass 2 — graph reference resolution
- Pass 3 — semantic integrity: precondition satisfiability, orphans and reachability, contradictions, coverage, INVEST and SPIDR gates, Propp checks, arc and telemetry checks
- Pass 4 — deterministic universe fixture assertions
- Genre profiles that turn checks on/off and set severity per domain (`nsm/meta.genre-profiles.yaml`)
- Serialization and AI context export (`tools/serialize.py`, `tools/nsm_context.py`)
- Ratification signing with stale-signature detection (`nsm-ratify`), graph-wide node rename (`nsm-rename`)
- Test Continuity: conformance of an implementation against the spec (`tools/continuity_*.py`, `tools/extract_pytest.py`)
- Graph visualizers (HTML, radial, Mermaid)
- MCP tools: `list_universes`, `validate_universe`, `serialize_universe`, `export_context`, `rename_node`, `get_schema`

## Markets Serviced

- **Primary Market**: Product and engineering teams at software companies; stated buyer is a VP Engineering or Head of Product at a Series B to pre-IPO SaaS company (`docs/VISION.md` § Go-to-Market)
- **Secondary Markets**: Any domain with a specifiable flow — proof-of-concept universes cover tabletop RPG, education, job search, issue triage, contracts
- **Geographic Focus**: Not stated (global)
- **Market Size**: [To be determined]

## Competitive Landscape

- **Direct Competitors**: GitHub Spec-Kit, Kiro (both work on flat markdown with no typed edges — `docs/VISION.md`)
- **Indirect Competitors**: Gherkin/BDD suites, Pact, ArchUnit, Jira/Confluence/Docs PRDs, UML, SHACL/RDFS
- **Key Differentiators**: Validation over the typed graph across features, not one artifact at a time
- **Competitive Advantages**: Deterministic Passes 1–3; scenes double as eval fixtures; world rules act as NFRs; open schema (Apache-2.0) with a source-available engine

## Key Personas

Drawn from `universes/story-complete/characters/`.

### Primary Users

| Persona | Role | Goals | Pain Points | Success Metrics |
|---------|------|-------|-------------|-----------------|
| Jordan (`character.spec-author`) | Senior Product Manager | Author a universe once so architecture, tests, UI and tickets follow from it; make the validator the authority | Specs drift; stakeholders read them differently; vague specs that look complete | Validator passes; zero contradictions between spec and shipped feature |
| Priya (`character.engineering-lead`) | Engineering Lead | Read bounded contexts, event flows and NFR contracts from serialized JSON; validate before committing to an architecture | Prose PRDs with implicit contexts and missing NFRs; contradictions found in staging | No orphaned or unsatisfiable scenes before design starts; conformance report against the implementation |

### Secondary Users

| Persona | Role | Goals |
|---------|------|-------|
| AI agents / MCP clients (Claude Code, Cursor, Cowork) | System actors | Consume serialized universes and context exports; draft nodes inside the validator's guardrails |
| BDD practitioners | Adoption segment | Specs as executable fixtures |

### Administrators/Operators

| Persona | Role | Responsibilities |
|---------|------|------------------|
| Spec-repo maintainer | Platform / DevOps | Pin the engine version, wire the Action and branch protection, supply the PAT for the private engine repo |
| Ratifier | Spec owner | Sign nodes with `nsm-ratify`; act on stale signatures |

## User Flows

- **Primary Flow**: Author a node (Claude Code, Cowork or an editor) → validate locally (PostToolUse hook, pre-commit hook, or `nsm-validate --path`) → fix Pass 1–3 findings → PR runs the Action merge gate → branch protection blocks blocking findings
- **Onboarding**: Install the engine from a pinned release wheel → copy the spec-repo template and CLAUDE.md (or use `/new-universe`) → optionally add the MCP server (`[mcp]` extra) or the plugin
- **Key Workflows**:
  - Spec authoring (manual, AI-assisted, plugin-assisted)
  - Contradiction resolution (human gate on `contradicts` edges)
  - Export and consume (serialized JSON, AI context, Gherkin, architecture brief)
  - Ratification
  - Continuity conformance (gaps between spec and implementation)

## Success Metrics & KPIs

### Business Metrics
- Pricing undefined (Pro / API tiers "TBD"); conversion moment is the first Continuity report (`docs/VISION.md`, `docs/SALES-FUNNEL.md`)

### Product Metrics
- Activation milestones: first node authored; first Pass 1–3 green; first `follows_from`; universe reaches 10+ nodes; Action added to CI (`docs/SALES-FUNNEL.md`)
- One internal pilot team onboarded (Goal #15)

### Technical Metrics
- Uptime and latency targets live in `.sparkle/quality.md`, as the `availability-slo` and
  `latency` dimensions, so each number is written once
- Determinism: same input, same output; no CI check flips on re-run
- Gate-integrity bugs trend to zero (Goal #19)

## Integration Points

### External Systems

| System | Purpose | Protocol | Direction |
|--------|---------|----------|-----------|
| MCP clients (Claude Code, Cursor, Claude Desktop, Cowork) | Validate, serialize, export context, rename, get schema | MCP over stdio only | Inbound |
| GitHub Actions | In-runner merge gate; downloads the pinned engine wheel | Composite action (`action.yml`) | Outbound (release download) |
| Claude Code / Cowork plugin | Skills, commands, MCP wiring | Plugin (`plugin/`) | Inbound |
| pytest results | Input to Test Continuity | File extraction (`tools/extract_pytest.py`) | Inbound |

### APIs Consumed

| API | Provider | Purpose |
|-----|----------|---------|
| GitHub Releases | GitHub | Engine wheel download in the Action (PAT-authenticated) |
| Claude API | Anthropic | Planned only — reasoning modules are registered in `nsm/meta.reasoning-modules.yaml`; no code calls a model today |

### APIs Provided

| API | Purpose | Consumers |
|-----|---------|-----------|
| MCP tools (6) | Validation and serialization | AI coding agents |
| `nsm-*` console scripts | Local, hook and CI validation | Engineers, hooks, CI |
| Serialized universe JSON | Spec handed to downstream tools and AI | Architecture-brief and test generation |

### Data Sources

| Source | Type | Frequency |
|--------|------|-----------|
| Universe markdown nodes with JSON front-matter | Files in git | Every edit / commit / PR |
| `nsm/meta.*.yaml` | Config files | Every run |

## Constraints & Assumptions

### Business Constraints

- Dual licence (`docs/LICENSING.md`): engine under PolyForm Internal Use 1.0.0; schema, meta files, templates, docs and universes under Apache-2.0
- No external contributions until a CLA exists; single owner
- Pilot gated on a prior-inventions / IP decision

### Technical Constraints

- Python ≥ 3.11 (`tomllib`)
- Passes 1–3 are stdlib + PyYAML only: no Docker, no service, no network
- Determinism boundary: no LLM call outside a registered reasoning module (`universes/story-complete/rules/rule.determinism-boundary.md`)
- MCP server is stdio only, with no authentication
- Engine repo is private, so consumers need a PAT

### Assumptions

- Teams already have authoring tools (Claude, Cursor); the product only needs to provide validation
- Narrative coherence is a better defect detector than structural rubrics
- The PR gate, not local hooks, is the enforcement tier for Cowork-authored changes

## Risks

| Risk | Likelihood | Impact | Mitigation |
|------|------------|--------|------------|
| Moat not defended: graph not derivable from existing artifacts, or kernel stays at reachability checking | High | High | Goal #16 candidates (universe ingest, satisfiability solving) |
| Cowork plugin hooks dropped silently, giving a false sense of validation | High (known) | High | PR gate is the enforcement tier |
| Gate-integrity defects in shipped surfaces | Medium | High | Bug-hunt remediation; Goal #19 ratchet |
| Graph traversal cost at 100+ nodes (unvalidated) | Unknown | Medium | `nsm/meta.scalability-constraints.yaml` |
| Strategy docs contradict each other (retired surfaces still described) | Present | Medium | Flagged in ROADMAP Repository Health |
| No pricing; hosted tier shelved; single owner | High | High | Internal pilot first |

## Open Questions

- [ ] Cowork tier shape (Goal #17)
- [ ] Mandate Pydantic, or keep stdlib + PyYAML only?
- [ ] Register `module.emotional-arc-review` and `module.edge-inference`, or drop the commitment?
- [ ] Reconcile the Obsidian / Web-CMS retirement across PRINCIPLES, VISION and ROADMAP
- [ ] Pro / API pricing

## Git Configuration
- **Repository**: Yes
- **Provider**: GitHub
- **CLI Available**: gh
- **Remote URL**: https://github.com/marc-gardiner/story-complete
- **Default Branch**: main
- **Metadata Branch**: main
- **Close Strategy**: push-and-pr

## Document History

| Date | Author | Changes |
|------|--------|---------|
| 2026-11-11 | /sparkle:ignite (explorer agents) | Initial creation |

## Last Refreshed

2026-11-11
