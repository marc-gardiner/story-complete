# C4 Manifest

<!--
  This file is the source of truth for /sparkle:c4 idempotency. It tracks every
  source directory the c4-code agent has walked, along with a content hash and
  a pointer to its generated doc. The orchestrator reads this file on every run
  to decide which subtrees to re-walk.

  Hash semantics:
  - `content_hash` is sha-256 of the directory's file inventory line
    (relative file path + size + mtime, sorted) for files matching the include
    patterns. It is NOT a hash of file contents — that would be too expensive
    on large codebases. The included-files signature is sufficient to detect
    add/remove/modify events.
  - When a project is in a git repo with a clean working tree, the orchestrator
    MAY substitute the directory's git tree hash (`git ls-tree -r <commit> -- <dir>`)
    for a more deterministic signature. The chosen strategy is recorded in
    `hash_strategy` for each entry.

  Status semantics:
  - `up-to-date`: hash matches; doc exists; skip on next run
  - `dirty`: hash mismatched; queued for re-walk
  - `new`: directory discovered this run, no prior doc
  - `archived`: directory no longer exists in the source tree; doc moved to
    `archive/` for historical reference
-->

## Run Metadata

- **Plugin Version**: 20.0.1
- **Last Run ID**: 20261111-c4init
- **Last Run At**: 2026-11-11T13:56:22Z
- **Hash Strategy**: git-tree (non-recursive per directory: `git ls-tree HEAD -- <dir>/ | sha256sum`, first 16 hex; each walk covers that directory only, not its subdirectories)
- **Scope**: full
- **Levels Built**: code,component,container,context
- **IaC Adapters Used**: ci-workflow (image-source cross-reference only; no Dockerfile, K8s, Terraform or PaaS files)

## Counters

| Metric | Value |
|--------|-------|
| Directories walked this run | 7 |
| Directories reused from prior run | 0 |
| Directories archived this run | 0 |
| c4-code docs total | 7 |
| Components | 5 |
| Containers | 7 |
| IaC compute resources | 0 |
| IaC stateful resources | 0 |
| IaC messaging resources | 0 |
| IaC inferred containers (no backing) | 7 |
| Boundary resource types | 4 |
| Entities total | 0 |
| Entities persisted | 0 |
| Entities orphan (no container) | 0 |
| Lifecycle entries total | 0 |
| Lifecycle OWNS claims | 0 |
| Lifecycle CONTRIBUTES claims | 0 |
| Lifecycle CONSUMES claims | 0 |
| Lifecycle conflicts (CONFLICT severity) | 0 |
| Lifecycle orphans (writers but no OWNS) | 0 |
| Lifecycle leaks (CONSUMES claim but writes found) | 0 |
| Image-trace: traced | 0 |
| Image-trace: external | 0 |
| Image-trace: untraceable | 0 |

## Excluded Patterns

The following patterns are excluded from C4 walks (configurable via `/sparkle:c4 --exclude <pattern>`):

```
node_modules/
.git/
.venv/
venv/
__pycache__/
build/
dist/
out/
target/
.next/
.nuxt/
coverage/
.cache/
vendor/
```

## Code-Level Entries

<!-- AUTO-MANAGED: code-entries -->

| Directory | Hash Strategy | Content Hash | Last Walked | Status | Doc |
|-----------|--------------|--------------|-------------|--------|-----|
| `.claude/hooks` | git-tree | 36c8f84a8abdc103 | 2026-11-11T13:56:22Z | up-to-date | [code/c4-code-claude-hooks.md](./code/c4-code-claude-hooks.md) |
| `nsm` | git-tree | b5b1fc385b99b655 | 2026-11-11T13:56:22Z | up-to-date | [code/c4-code-nsm.md](./code/c4-code-nsm.md) |
| `nsm/test` | git-tree | 208a39ace03cc298 | 2026-11-11T13:56:22Z | up-to-date | [code/c4-code-nsm-test.md](./code/c4-code-nsm-test.md) |
| `scripts` | git-tree | c2c501b771aedc40 | 2026-11-11T13:56:22Z | up-to-date | [code/c4-code-scripts.md](./code/c4-code-scripts.md) |
| `templates/spec-repo/.claude/hooks` | git-tree | 6685cc0d1ce70f75 | 2026-11-11T13:56:22Z | up-to-date | [code/c4-code-templates-spec-repo-claude-hooks.md](./code/c4-code-templates-spec-repo-claude-hooks.md) |
| `tests` | git-tree | f11408f5e83d905f | 2026-11-11T13:56:22Z | up-to-date | [code/c4-code-tests.md](./code/c4-code-tests.md) |
| `tools` | git-tree | ffcac0f5534e9142 | 2026-11-11T13:56:22Z | up-to-date | [code/c4-code-tools.md](./code/c4-code-tools.md) |

<!-- /AUTO-MANAGED: code-entries -->

## Component-Level Entries

<!-- AUTO-MANAGED: component-entries -->

| Component | Constituent Code Docs | Lifecycle Hash | Last Synthesized | Status | Doc |
|-----------|----------------------|----------------|------------------|--------|-----|
| validator-engine | c4-code-nsm.md, c4-code-nsm-test.md | e3b0c44298fc1c14 (no lifecycle signals) | 2026-11-11T13:56:22Z | up-to-date | [components/c4-component-validator-engine.md](./components/c4-component-validator-engine.md) |
| tools | c4-code-tools.md | e3b0c44298fc1c14 (no lifecycle signals) | 2026-11-11T13:56:22Z | up-to-date | [components/c4-component-tools.md](./components/c4-component-tools.md) |
| path-analysis-scripts | c4-code-scripts.md | e3b0c44298fc1c14 (no lifecycle signals) | 2026-11-11T13:56:22Z | up-to-date | [components/c4-component-path-analysis-scripts.md](./components/c4-component-path-analysis-scripts.md) |
| edit-hooks | c4-code-claude-hooks.md, c4-code-templates-spec-repo-claude-hooks.md | e3b0c44298fc1c14 (no lifecycle signals) | 2026-11-11T13:56:22Z | up-to-date | [components/c4-component-edit-hooks.md](./components/c4-component-edit-hooks.md) |
| test-suite | c4-code-tests.md | e3b0c44298fc1c14 (no lifecycle signals) | 2026-11-11T13:56:22Z | up-to-date | [components/c4-component-test-suite.md](./components/c4-component-test-suite.md) |

<!--
  Lifecycle Hash = sha256 of the concatenation of every constituent c4-code
  doc's Lifecycle Signals subsections (sorted by doc path), plus the per-entity
  USER-MANAGED `lifecycle-notes-*` block bodies preserved in the per-component
  doc (sorted by entity slug). When this hash is unchanged from the prior run
  AND every constituent code doc is up-to-date, the per-component lifecycle
  synthesis is skipped.
-->

<!-- /AUTO-MANAGED: component-entries -->

## Container-Level Entries

<!-- AUTO-MANAGED: container-entries -->

| Container | Class | Primary IaC Resource | Image Trace | Components | Last Synthesized | Status | Doc |
|-----------|-------|---------------------|-------------|------------|------------------|--------|-----|
| validator-cli | Compute | inferred:validator-cli (no IaC) | n/a | validator-engine | 2026-11-11T13:56:22Z | up-to-date | [containers/c4-container-validator-cli.md](./containers/c4-container-validator-cli.md) |
| tools-cli | Compute | inferred:tools-cli (no IaC) | n/a | tools | 2026-11-11T13:56:22Z | up-to-date | [containers/c4-container-tools-cli.md](./containers/c4-container-tools-cli.md) |
| mcp-server | Compute | inferred:mcp-server (no IaC) | n/a | tools (mcp_server.py subset) | 2026-11-11T13:56:22Z | up-to-date | [containers/c4-container-mcp-server.md](./containers/c4-container-mcp-server.md) |
| github-action-merge-gate | Compute | inferred:github-action-merge-gate (no IaC) | n/a | validator-engine | 2026-11-11T13:56:22Z | up-to-date | [containers/c4-container-github-action-merge-gate.md](./containers/c4-container-github-action-merge-gate.md) |
| claude-code-hooks | Compute | inferred:claude-code-hooks (no IaC) | n/a | edit-hooks | 2026-11-11T13:56:22Z | up-to-date | [containers/c4-container-claude-code-hooks.md](./containers/c4-container-claude-code-hooks.md) |
| path-analysis-scripts | Compute | inferred:path-analysis-scripts (no IaC) | n/a | path-analysis-scripts | 2026-11-11T13:56:22Z | up-to-date | [containers/c4-container-path-analysis-scripts.md](./containers/c4-container-path-analysis-scripts.md) |
| ci-release-pipeline | Compute | inferred:ci-release-pipeline (no IaC) | n/a | test-suite | 2026-11-11T13:56:22Z | up-to-date | [containers/c4-container-ci-release-pipeline.md](./containers/c4-container-ci-release-pipeline.md) |

<!-- /AUTO-MANAGED: container-entries -->

## Entity-Aggregation Entry

<!--
  AUTO-MANAGED by the orchestrator after Step 5b.5 (entity aggregation).
  Records the last run of the c4-entity-aggregator agent and the input
  hash that gates re-dispatch. When the input_hash matches the prior
  run's value AND c4-entities.md exists, Step 5b.5 is skipped.

  input_hash = sha256(
    sorted(c4-code Entities sections) ⊕
    sorted(container inventory rows: resource_id + class) ⊕
    sorted(USER-MANAGED data-classification-overrides blocks)
  )
-->

<!-- AUTO-MANAGED: entity-aggregation-entry -->

| Last Run | Input Hash | Entities Total | Persisted | Orphan | Compliance Scope | Status | Doc |
|----------|-----------|---------------:|----------:|-------:|------------------|--------|-----|
| 2026-11-11T13:56:22Z | NOT-COMPUTED (aggregator had no hashing tool; recompute before using as a gate) | 0 | 0 | 0 | none | COMPLETE | [c4-entities.md](./c4-entities.md) |

<!-- /AUTO-MANAGED: entity-aggregation-entry -->

## Glossary Entry

<!--
  AUTO-MANAGED by the orchestrator after Step 5b.7 (glossary aggregation).
  Records the last run of the c4-glossary-aggregator agent and the input
  hash that gates re-dispatch. When the terms_input_hash matches the prior
  run's value AND c4-glossary.md exists AND --refresh-from is not
  `glossary | component | code`, Step 5b.7 is skipped.

  terms_input_hash = sha256(
    sorted(c4-code-*.md Terms sections) ⊕
    sorted(c4-component-*.md Glossary sections, including USER-MANAGED
           bounded-context-exclusivity blocks)
  )
-->

<!-- AUTO-MANAGED: glossary-entry -->

| Field | Value |
|---|---|
| Last run | 2026-11-11T13:56:22Z |
| Terms input hash | 9ae0aa7f8939ac0f92d91826e9f773e4ff3bafadbeb42249c929b7a6441a8ba1 |
| Status | COMPLETE |
| Canonical count | 49 |
| Ambiguity count (pending) | 0 |
| Ambiguity count (ratified this run via carryover) | 1 |
| Bounded-context exclusions | 0 |
| USER-MANAGED decisions carried over | 1 |
| Doc path | .sparkle/c4/c4-glossary.md |

<!-- /AUTO-MANAGED: glossary-entry -->

## Infrastructure Resources (IaC Inventory)

<!--
  AUTO-MANAGED: produced by the c4-container agent's master pass and persisted
  by the orchestrator. The c4-verifier (iac mode) re-walks IaC files independently
  and cross-checks against this list — discrepancies surface as INVENTORY_DRIFT.

  Compute / Stateful / Messaging classifications follow the taxonomy in
  ${CLAUDE_PLUGIN_ROOT}/context/c4-iac-adapters.md.
-->

<!-- AUTO-MANAGED: iac-inventory -->

| Resource ID | Type | Class | IaC Source | Image / Runtime | Maps to Container | Status |
|-------------|------|-------|-----------|-----------------|-------------------|--------|
| inferred:validator-cli | Python wheel CLI (nsm package) | Compute | none (pyproject.toml [project.scripts]) | n/a | validator-cli | inferred |
| inferred:tools-cli | Python wheel CLI (tools package) | Compute | none (pyproject.toml [project.scripts]) | n/a | tools-cli | inferred |
| inferred:mcp-server | stdio child process (nsm-mcp) | Compute | none (pyproject.toml; plugin/.mcp.json) | n/a | mcp-server | inferred |
| inferred:github-action-merge-gate | GitHub composite action job | Compute | none (action.yml (not an adapter type)) | n/a | github-action-merge-gate | inferred |
| inferred:claude-code-hooks | Claude Code hook scripts | Compute | none (.claude/settings.json) | n/a | claude-code-hooks | inferred |
| inferred:path-analysis-scripts | Offline CLI scripts | Compute | none (scripts/*.py) | n/a | path-analysis-scripts | inferred |
| inferred:ci-release-pipeline | GitHub Actions workflows | Compute | none (.github/workflows/validate.yml, release.yml) | n/a | ci-release-pipeline | inferred |

<!-- /AUTO-MANAGED: iac-inventory -->

## Pending Approvals

<!--
  Files where the c4-container or c4-context agent's regeneration would have
  removed or materially altered existing entries, and either (a) the user
  deferred a decision, or (b) /sparkle:c4 ran with --reject-all.

  The .proposed.md and .pending-approval.md files persist on disk until the
  user reconciles them manually (or reruns with --accept-all to override).

  Empty when no approvals are pending.
-->

<!-- AUTO-MANAGED: pending-approvals -->

| File | Proposed Content | Diff Report | Removals | Material Alterations | Reason |
|------|-----------------|-------------|---------:|---------------------:|--------|
| (none yet) | | | | | |

<!-- /AUTO-MANAGED: pending-approvals -->

## Boundary Infrastructure

<!--
  Non-container IaC resources counted at synthesis time. Informational; not
  used for verification gates. Useful for tracking the operational/security
  surface that surrounds the C4 containers.
-->

<!-- AUTO-MANAGED: boundary-infra -->

| Resource Type | Count | IaC Sources | Note |
|---------------|-------|-------------|------|
| ci_workflow_permissions | 1 | .github/workflows/release.yml | contents: write |
| ci_secret_token | 2 | action.yml; templates/spec-repo/.github/workflows/validate.yml | PAT names only; values never recorded |
| claude_code_hook_wiring | 1 | .claude/settings.json | |
| dockerignore | 1 | .dockerignore | stray; no Dockerfile |

<!-- /AUTO-MANAGED: boundary-infra -->

## Context Entry

<!-- AUTO-MANAGED: context-entry -->

| Last Synthesized | Status | Doc |
|------------------|--------|-----|
| 2026-11-11T13:56:22Z | COMPLETE | [c4-context.md](./c4-context.md) |

<!-- /AUTO-MANAGED: context-entry -->

## Inputs Tracked for Higher-Level Refresh

When any of the following inputs change, the orchestrator marks the corresponding higher-level doc as `dirty`:

| Input | Affects | Reason |
|-------|---------|--------|
| `.sparkle/product.md` (personas) | Context | Personas drive context-level diagrams |
| **All IaC files** (per the adapter glob in `${CLAUDE_PLUGIN_ROOT}/context/c4-iac-adapters.md`) | Container + IaC Inventory | Container topology = IaC inventory; any IaC change can add/remove/rename containers |
| `.sparkle/architecture.md` (component structure) | Container | Tech-stack mapping |
| Any constituent code-level entry | Component | Component is a synthesis of its code docs |
| Any constituent component | Container | Container groups components (and their per-component "Likely deployment" hints feed inferred-container detection) |
| Any constituent c4-code Entities section | Entity-Aggregation Entry | Entity rollup is regenerated when any source entity changes |
| Container inventory (resource_ids) | Entity-Aggregation Entry | Container_hint resolution depends on canonical inventory |
| Any constituent c4-code Lifecycle Signals subsection | Component (Entity Lifecycles) | Per-component lifecycle synthesis is regenerated when any source lifecycle signal changes |
| Any per-component Entity Lifecycles claim | Component master-index (cross-component-lifecycle-conflicts blocks) + verifier (lifecycle pass) | Cross-component reconciliation depends on the union of all per-component claims |

## Tracked Input Hashes

| Input | sha-256 (first 16) |
|---|---|
| `.sparkle/product.md` | 7fab980d0bdd7b57 |
| `.sparkle/technology.md` | 532c85d01df765f0 (before C4 annotation) |
| `.github/workflows/validate.yml` | afcb1bb9964338f2 |
| `.github/workflows/release.yml` | 474dabc16382c4bb |
