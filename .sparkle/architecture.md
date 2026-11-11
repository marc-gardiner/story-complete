# System Architecture

This file documents the shape of the system — where its components live, how they are wired, and the design and integration patterns that hold across them. It is the single home for structural facts, whether descriptive (what the layout is) or prescriptive (what shape new work takes).

## Component Structure

### Components/Modules

```
Validator engine (Passes 1–4):
- Path: nsm/
- Language: Python 3.11
- Source extensions: .py (private modules _<name>.py); registries are meta.*.yaml
- Test Directory: nsm/test/ (fixtures) + tests/test_pass*.py
- Test Framework: custom fixture runner (validate.py --test) + pytest

Meta registries (schema, connection types, gates, vocabularies, genre profiles):
- Path: nsm/meta.*.yaml (12 files)
- Language: YAML
- Source extensions: .yaml
- Test Directory: tests/test_meta_loader.py, test_gate_drift.py, test_enum_registry_drift.py
- Test Framework: pytest

Tools (serialize, context export, MCP server, visualizers, continuity, plugin builder):
- Path: tools/
- Language: Python 3.11
- Source extensions: .py; .html for visualizer templates only
- Test Directory: tests/test_serialize.py, test_nsm_context.py, test_mcp_server.py, test_continuity_*.py
- Test Framework: pytest

Universes (spec content):
- Path: universes/<name>/
- Language: Markdown with fenced JSON header
- Source extensions: .md ({prefix}.{kebab-case}.md); .yaml for valid-tags and canonical-glossary
- Test Directory: golden fixtures in nsm/test/test.golden-*
- Test Framework: the validator

Claude Code hooks:
- Path: .claude/hooks/
- Language: Python
- Source extensions: .py
- Test Directory: tests/test_protect_files.py
- Test Framework: pytest (subprocess)

Spec-repo template (pre-commit hook, CI merge gate, validate_node hook):
- Path: templates/spec-repo/
- Language: Bash / YAML / Python
- Source extensions: mixed
- Test Directory: tests/test_pre_commit_hook.py, test_workflows.py
- Test Framework: pytest

Plugin (generated):
- Path: plugin/
- Language: JSON / Markdown
- Source extensions: .json, .md — built by tools/build_plugin.py, never hand-edited
- Test Directory: tests/test_plugin_build.py + CI `claude plugin validate`
- Test Framework: pytest

GitHub Action and CI:
- Path: action.yml, .github/workflows/
- Language: YAML
- Source extensions: .yml
- Test Directory: tests/test_workflows.py
- Test Framework: pytest
```

### Shared/Common Code
- Location: `nsm/_node_io.py` (`NodeFile`, `Issue`, `load_nodes`), `nsm/_graph.py` (`UniverseGraph`), `nsm/_root.py` (universe-root resolution), `nsm/_canonical.py` (hashing), `nsm/_node_write.py` (single writer)
- Purpose: Node loading, graph model, root resolution and the one write path; reused by every tool in `tools/`

## System Architecture

### High-Level Architecture
```
  universes/<name>/*.md        nsm/meta.*.yaml
          │                          │
          ▼                          ▼
   _node_io.load_nodes ──► validate.validate_universe ──► _cli (text | json)
          │                   │  _PASSES table
          │                   ├─ Pass 1  schema conformance
          │                   ├─ Pass 2  reference resolution   (gated on 1)
          │                   ├─ Pass 3  semantic graph         (gated on 2)
          │                   └─ Pass 4  universe assertions    (gated on 2)
          │
          ├──► tools/serialize.py, tools/nsm_context.py ──► JSON / AI context
          ├──► tools/mcp_server.py (stdio) ──► MCP clients
          └──► tools/continuity_* ──► eval_result nodes ──► self-model

  action.yml (CI): download pinned wheel ──► pip install ──► nsm-validate
```

### Component Responsibilities
- **Validator engine (`nsm/`)**: Loads nodes, resolves the universe root, runs Passes 1–4, maps issue severities to a result; depends on PyYAML only
- **Meta registries (`nsm/meta.*.yaml`)**: Declare node types, fields, connection types, gate severities, vocabularies, genre profiles; the engine reads them at run time
- **Tools (`tools/`)**: Serialize universes, export AI context, regenerate the authoring guide, serve MCP, visualize graphs, run Continuity, build the plugin; reuse `nsm` loaders
- **Universes**: Spec content; `universes/story-complete/` is the self-model that specs this product
- **Action / CI**: The in-runner merge gate for spec repos; validate.yml and release.yml for this repo

### Data Flow Patterns

#### Validation
```
universe .md files → load_nodes → resolve root → Pass 1 → Pass 2 → Pass 3 / Pass 4 → issues → result → text|json
```
- **Trigger**: `nsm-validate` / `python nsm/validate.py`, PostToolUse hook, pre-commit hook, MCP `validate_universe`, the Action
- **Steps**: Each pass appends `Issue`s; a failed gate pass skips its dependents; the genre profile overrides check severities
- **Output**: Exit 0 pass, 1 a universe failed, 2 the root could not be resolved

#### Continuity
```
continuity_plan → pytest `scene` markers → continuity_manifest → continuity_check → eval_writer → eval_result nodes
```
- **Trigger**: Manual run against a universe and a pytest run
- **Steps**: Plan outcomes from the universe, extract test coverage from markers, compare, write immutable records
- **Output**: Conformance report; `eval_result.*` nodes with content hashes

## Design Patterns Used

### Registries as extension seams - validator passes and checks
- **Problem**: Adding a check should not mean editing the orchestrator's control flow
- **Implementation**: `_PASSES` (`(num, result_key, gates, callable)`), `PASS1_CHECKS`, `PASS3_CHECKS` tuples; MCP tool registration
- **Trade-offs**: Uniform shape and easy drift testing; every check must fit the accumulator signature
- **Example**: `nsm/validate.py`

### Data-driven rules - gate severities
- **Problem**: Severities and gate behaviour must be governed by documented YAML, not code
- **Implementation**: `gate_severity` reads from `meta.invest-gate.yaml`, `meta.spidr-gate.yaml`, `meta.genre-profiles.yaml`
- **Trade-offs**: Docs and code stay in step (BR-G11 drift test); YAML becomes load-bearing

### Fail loud - missing or unresolvable inputs
- **Problem**: A silent fallback can turn a misconfiguration into a green run over zero universes
- **Implementation**: Deferred `UNIVERSES_DIR_ERROR`, exit 2 on unresolved root, CORPUS fixture count check
- **Trade-offs**: More hard failures; no false greens

### Single writer - node header edits
- **Problem**: Several tools write facts into node headers (ratify, rename, eval)
- **Implementation**: `nsm/_node_write.py` is the one write path
- **Trade-offs**: One place to get canonicalization right

### Generated-artefact drift checks
- **Problem**: Generated files (authoring guide, plugin) drift from their sources
- **Implementation**: `--check` modes in `tools/nsm_context.py guide` and `tools/build_plugin.py`, run in CI and pytest

### Self-hosting
- **Problem**: The product's own spec must not drift from its behaviour
- **Implementation**: `universes/story-complete/` specs the validator; it validates itself and emits a self-model INFORM

## Integration Patterns

### MCP server
- **Type**: Tool API
- **Protocol**: MCP over stdio (FastMCP); refuses any other transport
- **Direction**: Inbound
- **Contract**: `tools/mcp_server.py`, `docs/MCP.md`

### GitHub Action merge gate
- **Type**: CI composite action
- **Protocol**: `gh release download` of a pinned wheel (PAT), then `nsm-validate` in the runner
- **Direction**: Outbound download; validation itself makes no network call
- **Contract**: `action.yml`

### Claude Code plugin and hooks
- **Type**: Editor integration
- **Protocol**: Claude Code plugin manifest + PreToolUse/PostToolUse hooks
- **Direction**: Inbound
- **Contract**: `plugin/` (generated), `.claude/settings.json`, `templates/spec-repo/`

<!-- AUTO-MANAGED: c4-architecture-start -->
## C4 Architecture

<!--
  This section is auto-managed by /sparkle:c4. Run /sparkle:c4 to refresh.
  Do not hand-edit between the AUTO-MANAGED markers — edits are overwritten.
-->

This project's architecture is documented at four progressively zoomed-in C4 levels:

| Level | Audience | Document |
|-------|----------|----------|
| 1. Context | Everyone | [.sparkle/c4/c4-context.md](./c4/c4-context.md) — system purpose, personas, externals |
| 2. Container (index) | Tech-aware stakeholders | [.sparkle/c4/c4-container.md](./c4/c4-container.md) — one-line-per-container index |
| 2. Container (diagram) | Tech-aware stakeholders | [.sparkle/c4/c4-container-relationships.md](./c4/c4-container-relationships.md) — system-wide topology + cross-container matrix |
| 2. Container (detail) | Developers | [.sparkle/c4/containers/](./c4/containers/) — per-container deep-dive (always-on) |
| 3. Component (index) | Developers | [.sparkle/c4/c4-component.md](./c4/c4-component.md) — components grouped by container |
| 3. Component (diagram) | Developers | [.sparkle/c4/c4-component-relationships.md](./c4/c4-component-relationships.md) — cross-component dependency graph |
| 3. Component (detail) | Developers | [.sparkle/c4/components/](./c4/components/) — per-component deep-dive |
| 4. Code | Developers maintaining specific code | [.sparkle/c4/code/](./c4/code/) — per-directory docs |

**Entry point**: [.sparkle/c4/c4-index.md](./c4/c4-index.md)

### How Agents Should Use the C4 Docs

- **Spec Writer** (`/sparkle:spec`): read `c4-context.md` and `c4-container.md` to ground plans in the existing system shape. Drill into specific components only when the task affects them.
- **TDD Agent** (`/sparkle:build`): when introducing or modifying a component, read its `components/c4-component-<name>.md` first. Update the affected component doc as part of the build (or rerun `/sparkle:c4` after the build).
- **TDD Agent**: use `c4-component.md` (the lean index) to find which component owns the code under test, then read its `components/c4-component-<name>.md` detail doc for interface signatures and integration points worth covering.
- **Reflection Agent**: cite C4 levels when reflecting on architectural drift ("This task added cross-container traffic not yet in c4-container.md").
- **E2E Walker**: use `c4-container.md` to identify which container's UI surface a journey is walking.

### Refresh Cadence

`/sparkle:c4` is idempotent. Re-run when:
- A new component, service, or container is introduced
- Deployment topology changes (split, merge, new datastore, new external integration)
- Before a major release that needs current architecture artifacts
- After significant refactors

It only re-walks subtrees whose source-directory hashes have changed.

**Last refreshed**: 2026-11-11T13:56:22Z
**Plugin version**: 20.0.1

<!-- AUTO-MANAGED: c4-architecture-end -->

## Recent Architecture Changes

### 2026-07-22 - Hosted tier removed
- **What Changed**: Supabase API-key backend and hosted MCP transport removed; MCP server is stdio only
- **Reason**: Phase 4 (hosted SaaS) shelved
- **Trade-offs**: No network surface or auth to maintain; no hosted offering
- **Affected Components**: `tools/mcp_server.py`, packaging extras

---

## Notes

- Keep this file updated during the BUILD phase when architectural changes occur
- Document patterns and trade-offs to help future developers understand design decisions
- Link to specific code locations where patterns are implemented
- Update diagrams to reflect current architecture
- Update Component Structure when adding new modules or services
