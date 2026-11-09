# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

---

## What This Project Is

**Story Complete** is a narrative modelling tool built on the **Narrative State Machine (NSM)** architecture. Specifications are markdown files organized as narrative nodes: characters, locations, objects, scenes, stories, arcs, and rules. The graph connecting them emerges from narrative relationships declared in each file's `connections` block. Each scene is a state transition, `preconditions` are the guard conditions, and `world_change` is the transition output.

Eight universes live in `universes/`:
- **Career Compass** — an AI-powered career guidance product (primary universe; tags: `career-compass`)
- **Curse of Strahd** — a game-campaign universe; canonical example of rule #7 (the Tarokka condition pattern); largest universe (tags: `curse-of-strahd`)
- **Three Pigs** — a POC/demo universe using the Three Little Pigs narrative (tags: `three-little-pigs`)
- **Plausible Analytics** — an open source product brief POC (directory: `universes/plausible/`, id: `universe.plausible`)
- **Curriculum Unit** — a serialized-drama universe validating prerequisite chains and serialized character development (directory: `universes/curriculum-unit/`, id: `universe.curriculum-unit`)
- **Story Complete** — the self-model universe; the product spec'd with itself; must stay current with every shipped capability (tags: `story-complete`)
- **Requirements Conflict** — contract genre POC (`contradicts`-as-warning)
- **Issue Triage** — maintenance-service genre POC (`branching_outcomes_required`)

**Directory layout:**
- `docs/` — README.md, SETUP.md, ROADMAP.md, CHANGELOG.md, PRINCIPLES.md, VISION.md, BUSINESS-RULES.md (the BR catalogue), AUTHORING.md + AUTHORING-GUIDE.generated.md (the schema-derived field reference), VERSIONING.md (engine release policy), LICENSING.md (dual-license boundary), `runbooks/` (authoring; contradiction resolution)
- `tools/` — serialize.py, nsm_context.py (context export + `guide`), visualize.py, mcp_server.py
- `templates/` — CLAUDE.md (implementation projects), spec-repo-CLAUDE.md (authoring), cowork-project-instructions.md, `spec-repo/` (hooks + CI merge gate)
- `action.yml` — the composite GitHub Action; the in-runner merge gate
- `nsm/` — meta.\* schema files, reasoning module registry, and validation test fixtures (the governance framework)
  - `meta.schema.yaml` — node type definitions and required fields (v1.16)
  - `meta.domain-vocabulary.yaml` — canonical term definitions (authoritative for all prose usage)
  - `meta.story-taxonomy.yaml` — story and scene type registry; coverage rules; INVEST gate reference
  - `meta.invest-gate.yaml` — INVEST quality gate spec; Pass 3 structural checks; Pass 4 module reference
  - `meta.spidr-gate.yaml` — SPIDR decomposition gate spec; Pass 3 structural checks; Pass 4 module reference
  - `meta.connection-types.yaml` — edge type definitions
  - `meta.variable-injection.yaml` — {{scope.field}} resolution rules
  - `meta.reasoning-modules.yaml` — registered LLM reasoning modules (Pass 4)
  - `meta.scalability-constraints.yaml` — known risks and experimental patterns
  - `test/` — deterministic regression fixtures for the NSM validator (all fixtures must pass before any PR — see `nsm/test/README.md` for the index)
- `universes/` — one subdirectory per universe; each follows the same internal layout:
  - `characters/` — character nodes (who inhabits this world)
  - `locations/` — location nodes (where interactions occur)
  - `objects/` — object nodes (what characters interact with)
  - `scenes/` — scene nodes (atomic interactions — the eval fixtures)
  - `stories/` — story nodes (user journeys)
  - `rules/` — rule nodes (world rules / NFRs)
The folder structure is the ontology. Each subfolder corresponds to one node type.

---

## The Enforcement Principle

Stop thinking of the spine as something the model should respect. Start thinking of it as something the model cannot violate without being caught. Make every override a deterministic, catchable graph violation — that is what the Continuity conformance check is for, and it is the thing only a graph can give you. **Persuasion → enforcement.**

This is the load-bearing idea behind the architecture. An LLM will reliably revert to its training priors over any context you give it — the "knowledge conflict" failure mode is documented and universal, and it is the central unsolved problem of every spec-driven tool in the field. Story Complete does not try to win that fight by prompting harder. It wins by making the typed graph the authority: when generated output overrides the spine, the deterministic validator catches the resulting violation (unsatisfiable precondition, contradicted outcome, orphaned scene) and rejects it. The determinism boundary (Rule #1) is not a performance optimisation — it is what makes the spine non-overridable.

---

## Non-Negotiable Rules

### 1. Determinism boundary
Never add a Claude API call outside of a registered reasoning module.
Reasoning modules are registered in `nsm/meta.reasoning-modules.yaml`.
The graph parser, integrity checker, and coverage tools are always deterministic.

### 2. Scenes are the fixtures
Never create a separate fixture file for a scene's test inputs.
The scene's `## Setup` section is the fixture. The `## Expected Outcomes` section is the assertion list. The `## When It Goes Wrong` section is the adversarial case set.

### 3. Rules govern objects, not the reverse
Rule nodes declare `applies_to` pointing at object node IDs.
Object nodes do not define performance thresholds or security constraints inline.
This is Design by Contract's **invariant**: a constraint is declared separately from the
thing it constrains, or it is not an invariant — it is just another field on the object.

### 4. Contradictions must be resolved before merge
Any scene with a `contradicts` connection is merge-blocked.
The contradiction must be resolved — one scene corrected, or a design decision documented and both scenes updated — before either scene can merge.

### 5. Meta files are the source of truth for schemas
Never infer a schema from an example file.
Always read `nsm/meta.schema.yaml` and `nsm/meta.connection-types.yaml` before authoring a new node.

### 6. World changes must be satisfiable
Every scene `precondition` must be producible by the `world_change` of some earlier scene in a story containing this scene. Unsatisfiable preconditions are orphaned scenes.
A scene is a **contract** in Meyer's sense: `preconditions` are what must hold before it
(the statechart **guard**), `world_change` is what it guarantees after (the
**postcondition**), and rule nodes are the **invariants** across both. What Story Complete
adds is that satisfiability is checked *across the path* — whether some upstream
postcondition can produce this guard at all. Full vocabulary map:
`universes/story-complete/canonical-glossary.yaml` § `borrowed_vocabulary`.

### 7. Graph flatness over permutative branching
When authoring any story arc that could produce multiple branches, prefer world-state conditions (`condition.` nodes) that keep the graph flat over branching paths that create combinatorial explosion. The Tarokka card reading in Curse of Strahd is the canonical example: the obligation to gather artifacts is constant; only the world-state variable (location) differs. Model this as: one `story.tarokka-reading` that sets `condition.artifact-location-known`, then downstream stories that reference the condition as a typed precondition. This avoids N×M path proliferation while preserving NSM integrity.

---

## Node File Format

Every node is a markdown file with a JSON front-matter block in a fenced code block, followed by free-form prose. Full format reference and variable injection scope table: `docs/AUTHORING.md`.

---

## File Naming Convention

```
{prefix}.{kebab-case-name}.md
```

| Prefix | Folder | Type |
|---|---|---|
| `character.` | `universes/{name}/characters/` | Character |
| `location.` | `universes/{name}/locations/` | Location |
| `object.` | `universes/{name}/objects/` | Object (capability) |
| `scene.` | `universes/{name}/scenes/` | Scene (interaction + eval) |
| `story.` | `universes/{name}/stories/` | Story (user journey) |
| `arc.` | `universes/{name}/arcs/` | Arc (epic, optional) |
| `rule.` | `universes/{name}/rules/` | World rule (NFR) |
| `condition.` | `universes/{name}/conditions/` | Named world state (reusable predicate) |
| `eval_result.` | `universes/{name}/eval_results/` | Immutable evaluation run record |
| `universe.` | `universes/{name}/` | Universe governance node |
| `module.` | `nsm/` | Reasoning module |
| `meta.` | `nsm/` | Meta / System |

---

## NSM Validator (`nsm/validate.py`)

```bash
python nsm/validate.py --universe career-compass   # single universe
python nsm/validate.py                             # all universes
python nsm/validate.py --test                      # regression suite
```

Pass 1: schema conformance. Pass 2: reference resolution. Pass 3: semantic graph (preconditions, coverage, INVEST, SPIDR). Pass 4: universe fixture assertions. Pass 3 skipped for `stub` nodes; if Pass 2 fails, Pass 3 is skipped. No dependencies beyond Python stdlib + PyYAML. See `nsm/test/README.md` for the full fixture index.

**Universe root resolution (BR-G12).** This repo uses the default `universes/`. A consuming repo may declare its own root in `.story-complete.toml` (`universes_root = "universe"`), so the engine adapts to a repo's existing layout instead of dictating it. `nsm-context root` prints what resolved; the hooks call it rather than keeping their own copy of the convention. A declared root that does not exist is a blocking failure — never a silent fallback, and never a green run over zero universes. Exit `2` means the root could not be resolved; exit `1` means a universe failed validation.

---

## Connection Semantics

Connections are typed claims, not metadata. Each carries a specific meaning enforced by the integrity checker.

| Connection | What it declares |
|---|---|
| `follows_from` | Causal dependency — this node cannot occur without the referenced node having occurred first. The backbone of the plot graph. Circular chains are a blocking error. |
| `leads_to` | Inverse of `follows_from` — informational from the enabling side. Declare only when the earlier node's reviewer needs to know what it enables. |
| `contrasts_with` | Same character + location + object, different outcome. The design boundary between two variants. Both nodes must share at least two of: character, location, object. |
| `contradicts` | Expected outcomes cannot both be true — unresolved design decision. **Both nodes are merge-blocked** until the contradiction is resolved and documented. |
| `runs_parallel_to` | Simultaneous in the story-world. Signals potential shared-state conflict. May not coexist with `follows_from` on the same pair. |
| `foreshadows` | Planned but not yet authored. Target node need not exist. Replace with `follows_from` or `leads_to` once the target is authored. |
| `rules_in_effect` | Which world rules (NFRs) govern this scene. More than two on one scene triggers the SPIDR R-dimension signal. |
| `satisfied_by` | Which scenes produce the world state this `condition.` node asserts. Used by the validator to verify condition reachability. |
| `violated_by` | Which scenes un-satisfy (invalidate) this condition. Optional; a condition never invalidated declares none. |

---

## Development Workflow

Story Complete governs itself with its own framework. Every capability change must follow the same documentation-first discipline that the framework imposes on all other products. The authoritative principle is:

> **Documentation drives schema. Schema drives validator. Validator drives reference universes.**

### The required sequence for any validator capability change

```
1. docs/BUSINESS-RULES.md
   Define or update the BR ID: rule text, severity, source, condition, fixture name.
   If promoting GAP → ACTIVE, update the status column and fixture reference.
   If adding a new rule, assign the next BR ID and set status to GAP until the fixture exists.

2. universes/story-complete/  (self-model)
   Update the scene, object, or rule nodes that describe the capability you are adding.
   If the self-model does not declare the capability, it is unspecced — author the node first.
   Run `python nsm/validate.py --universe story-complete` before touching any other file.

3. nsm/meta.*.yaml  (only if a schema or taxonomy change is involved)
   New field → meta.schema.yaml + version bump + backfill across all active universes.
   New scene type → meta.story-taxonomy.yaml.
   New connection type → meta.connection-types.yaml.

4. nsm/test/{fixture}/  (fixture before code)
   Write the regression fixture that defines the expected pass/fail behaviour.
   The fixture is the spec for the check. The check must make this fixture pass — not the reverse.

5. nsm/_pass*.py  (implementation last)
   Implement the check. It must make the new fixture pass without breaking any existing fixture.
   Run `python nsm/validate.py --test` — all fixtures must pass before commit.
```

### What this means in practice

- If you are tempted to write validator code before updating `docs/BUSINESS-RULES.md`, stop. The rule does not exist until it is catalogued.
- If `universes/story-complete/` does not describe the check you are about to implement, the check is unspecced. Author the scene or object node first.
- If you write a fixture and the check makes it pass but the self-model is not updated, the PR is incomplete — the self-model and the implementation have drifted.
- Stub nodes in `universes/story-complete/` are a lagging indicator: they signal that the self-model has not caught up to the implementation. Every stub rule in the self-model is a governance debt.

### Scope of this rule

This sequence applies to:
- New validator checks (any pass)
- Changes to existing check severity or conditions
- New schema fields or node types
- New connection types
- New reasoning modules

It does not apply to:
- Pure authoring tasks within a non-self-model universe
- Prose-only changes to existing node files
- Tooling changes that have no effect on validation output

---

## Before Starting Any Task

### Story-scoped authoring session

When the authoring task involves a specific story, character arc, or narrative area in a universe with more than 40 nodes, follow this read sequence. Frontmatter (the JSON block at the top of each node file) is the graph layer — it contains the structure needed for authoring decisions. Prose sections (Setup, Interaction, Expected Outcomes) are the content layer — load on demand only.

**Step 1 — Discovery: scan all story frontmatter**
Glob `universes/{name}/stories/*.md`. For each file, read the JSON frontmatter block only (stop at the end of the fenced code block). Do not read prose sections at this step.
Extract per story: `id`, `story_type`, `tags`, `entry_conditions`, `scenes[]`, `world_effects`, `connections.follows_from`, `connections.leads_to`.
From this index, identify the target story (or stories) relevant to the authoring intent.

**Step 2 — Story node: full read**
Read the identified story node in full (frontmatter + prose). This is the primary authoring context for the story's emotional arc and thematic intent.

**Step 3 — Scene frontmatter: story scope only**
For each scene ID in `story.scenes[]`, read the JSON frontmatter block only. Do not read prose sections at this step.
Extract per scene: `id`, `primary_character`, `location`, `object`, `scene_type`, `preconditions`, `world_change`, `character_state`, `character_state_after`, `connections`.

**Step 4 — Upstream dependencies: 1-hop frontmatter**
For each `preconditions[].source` value that refers to a scene outside the target story, read only the `world_change[]` array from that scene's frontmatter. Do not read the full frontmatter of external scenes; do not recurse into their own preconditions.
Label these as "available from upstream" when constructing new scene preconditions.

**Step 5 — Referenced entity frontmatter**
For the unique set of `character`, `location`, and `object` node IDs referenced by story-scope scenes, read the frontmatter of each entity node.

**Step 6 — Prose on demand**
Read a scene's prose sections (Setup, Interaction, Expected Outcomes, When It Goes Wrong) only when the authoring task requires content knowledge: writing content that directly contrasts with or follows from that scene's narrative, or verifying that a new scene's outcomes are distinct from an existing scene's outcomes. Do not load prose for scenes outside the story scope unless they are the direct contrast target.

Do not:
- Load the full `nsm_context.py` export as the starting context for a story-scoped session
- Read prose sections during the discovery or scoping steps
- Expand upstream dependencies beyond 1 hop
- Read scene files outside the story scope unless they are precondition sources or named contrast targets

### Before authoring or modifying a node

1. Read `nsm/meta.schema.yaml` — the node type's required fields, optional fields, and allowed values
2. Read `nsm/meta.connection-types.yaml` — which connection types are valid for this node type
3. Read the referenced character, location, and object files the node will reference
4. Run `python nsm/validate.py --universe {name}` after authoring; resolve all errors before committing

### Before adding or modifying a validator pass or check

1. Read `universes/story-complete/` — the self-model universe specifies what the validator does; understand what is currently declared before extending it
2. Read `nsm/meta.schema.yaml` — if the new check references a schema field, confirm the field exists at the correct version
3. Add or update the regression fixture in `nsm/test/` before writing the check — fixture first, implementation second
4. Run `python nsm/validate.py --universe story-complete` before and after — the self-model must reflect the new capability

### Before modifying the schema (`meta.schema.yaml`)

1. Read the existing changelog block at the top of `meta.schema.yaml` — understand the versioning pattern
2. Read `universes/story-complete/` — the self-model must be updated in the same PR as any schema change
3. Confirm the change is additive (new optional field) or blocking (new required field) — required field additions require backfill across all active universes
4. Increment the schema version; add a changelog entry describing the change, its purpose, and whether existing nodes require changes

### Before modifying a reasoning module (`meta.reasoning-modules.yaml`)

1. Read the module's `input_contract` and `output_contract` — confirm the change is compatible
2. Increment `prompt_version` on the module — mismatch from eval baseline is a blocking error
3. Confirm `eval_ref` still applies; update or note if the eval needs revision
4. Do not add a module call outside this registry — the determinism boundary is a non-negotiable rule

### Before modifying a tool (`serialize.py`, `nsm_context.py`, `validate.py`)

1. Read `universes/story-complete/objects/` — the self-model declares what each tool does; check whether the change is already specced or is a new capability
2. If it is a new capability, update the relevant object node and any scenes that exercise it in the same PR
3. Run `python nsm/validate.py --universe story-complete` before and after — the self-model must reflect the new capability
4. Run `python nsm/validate.py --test` — all 94 fixtures must pass
5. Run `python -m pytest tests/ -q` — carries the drift checks (BR-G10 authoring guide, BR-G11 gate specs vs gate code, BR-G12 universe root resolution)

---

## Git Commit Conventions

```
feat(character): add character.career-changer
feat(scene): add scene.match-explanation-review
feat(story): add story.sparse-profile-journey
feat(rule): add rule.data-privacy
feat(validator): implement Pass 2 reference resolution
fix(scene): update sparse-profile threshold rationale
fix(validator): handle stub nodes in Pass 3 coverage check
refactor(meta): clarify world-change integrity rule
risk(meta): log contradiction-resolution latency concern
test(fixture): add test.stub-in-draft-scenes fixture
```

---

## Pre-PR Gate

Run `python nsm/validate.py --test` before any PR. All fixtures must pass. Any change to `universes/three-pigs/` must be verified against `test.golden-three-pigs` explicitly.

---

## Maintenance Triggers

See `docs/CONTRIBUTING.md` for maintenance triggers and schema version change checklist.

### Universe Self-Model

`universes/story-complete/` is the governing spec for this project's own development — the same relationship that any implementation project has with the universe it consumes. Read it before capability work begins. It declares what Story Complete does, what each tool produces, what each validator pass checks, and what the expected outcomes are. If the self-model does not describe a capability you are about to build, the capability is unspecced — author the node first.

After any capability change — new Pass 3 checks, new schema fields, new meta files, new serializer flags, changed outcomes, or retired features — inspect `universes/story-complete/` for necessary updates. Run `python nsm/validate.py --universe story-complete` before and after. Drift between the product and its own self-model is a documentation failure. This inspection is not optional and is not deferred to a later PR.

The validator enforces this structurally: running `python nsm/validate.py --universe story-complete` emits a Pass 3 INFORM identifying the universe as the self-model and reminding you to verify currency. That INFORM is expected and must remain in `test.golden-story-complete`.

---

## What Not To Do

- Do not open a PR without running the test corpus first — see Pre-PR Gate above
- Do not embed rule assertions inside object files
- Do not reference concrete technology (API names, database schemas, frameworks) in any node except `nsm/meta.reasoning-modules.yaml`
- Do not resolve a `contradicts` connection by removing it without documenting the design decision
- Do not set a scene's `pass_threshold` equal to the threshold of its contrasting adversarial scene
- Do not author a `character_gate` that references a character ID — gates reference character attributes
- Do not edit an `eval_result` node after creation — it is an immutable run record; create a new node for a new run
- Do not remove a `foreshadows` connection without replacing it with `follows_from` or `leads_to` once the target node is authored

---

# Sparkle Configuration
# (Added by /sparkle:ignite)

# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Sparkle

This project uses the **Sparkle** system for structured development and task management. All
Sparkle files live in `.sparkle/` at the project root. `/sparkle:go` is the single entrypoint —
it infers the next action (`status`, `continue`, `cd <slug>`, `cleanup`) from git state and is
the only command a new team member needs to know by heart; every other command documents itself
when read.

### Core Sparkle Files

- **`.sparkle/tasks/<slug>.md`** - Per-task file: full plan, user journey, implementation roadmap, and live execution state for one task. The slug **is** the task ID (kebab-case, derived from the task title — there are no numeric task IDs)
- **`.sparkle/sparkle-config.md`** - Machine-config only (auto-managed by `/sparkle:ignite`): version stamp and the v2 git keys `metadata_branch`, `protected_branches`, `pr_target`, `close_strategy`, `worktree_root`, plus the team roster, E2E defaults, glossary policy and the opt-in Story Complete `universe_path`. No prose
- **`.sparkle/product.md`** - Product & project context: project foundation, objectives, repository structure, key functionality, markets, personas, and integrations
- **`.sparkle/quality.md`** - Optional quality topology: per quality dimension, `enforce`, `advise`, `off` or `n/a — <reason>`, with its standard. A dimension it does not list keeps the registry's default; with no file, what the build already checks applies (fourteen enforced, three advised). Checked by `/sparkle:doctor` C17
- **`.sparkle/standards.md`** - How we build and how we test: guiding principles, code organization, testing patterns, and test execution (including the test commands)
- **`.sparkle/architecture.md`** - How the system is shaped: component structure, system architecture, design and integration patterns, C4 architecture
- **`.sparkle/technology.md`** - What we build it with: technology stack, external services, API & communication, and the lint/type-check/build commands
- **`.sparkle/roadmap/<feat-slug>.md`** - One file per roadmap feature (frontmatter: `version`, `status`, and Scout's `tasks:` graph)
- **`.sparkle/roadmap/versions/<version-slug>.md`** - One file per version; lists the feature slugs assigned to that version
- **`.sparkle/design/<slug>-[feature].md`** - Design decisions, prefixed with the task slug
- **`.sparkle/reflection/<slug>-capture.md`** - Short capture of how the task went, written by `/sparkle:verify`; `/sparkle:close` needs it
- **`.sparkle/reflection/<slug>-reflection.md`** - Optional deeper review, written by `/sparkle:reflect`
- **`.sparkle/completed/`** - Completed task close-out docs (`<slug>-*.md`)
- **`.sparkle/futures-ledger.md`** - One structural reading per closed task (each component number in its own column, nothing that sums them, and the files that task touched). Append-only. Written by `/sparkle:close`; a threshold crossing opens a roadmap item, never a task
- **`.sparkle/agent-rules/`** - User-authored rule files, loaded contextually by file pattern, path, or topic; `_learned/` under it holds the rules `/sparkle:close` extracts
- **`.sparkle/agent-rules-index.md`** - Generated index of `agent-rules/`, written by `/sparkle:rules-index`. Regenerate it rather than hand-editing
- **`.sparkle/.local/`** - Gitignored advisory cache; never a truth source, safe to delete at any time

There are **no mutable registry files** — git itself carries that state: the task registry is
`git ls-tree <metadata_branch> .sparkle/tasks/`, the progress timeline is `git log` on
`metadata_branch`, the learning timeline is `git log -- .sparkle/agent-rules/_learned/`.
`<metadata_branch>` comes from `.sparkle/sparkle-config.md`.

### Git Rules (v2)

Three invariants govern every Sparkle file interaction:

1. **No commits to protected branches.** All Sparkle writes happen on a routed branch (`feature/<slug>`, `task/<slug>`, `chore/sparkle-admin`, ...) and reach a protected branch via PR.
2. **Sparkle reads use `git show <branch>:...`, never the local working tree.** (Exception: a file the command is itself about to write, inside the active checkout it was routed to.)
3. **Sparkle refuses to run with uncommitted Sparkle edits.** If `git status --porcelain -- .sparkle/` is non-empty, commands HALT until you commit or stash.

Full routing table (which file bucket flows to which branch/PR): `${CLAUDE_PLUGIN_ROOT}/context/branch-routing.md`.

### Workflow

Scout splits a request into a graph of session-sized tasks, a human approves the graph, and it is
saved in the roadmap feature file — see `${CLAUDE_PLUGIN_ROOT}/context/scout.md`. Each task lists the
steps it keeps and the steps it drops, each drop with a reason. Which command starts it follows from that list:

- **Drops `spec`**: `/sparkle:task <slug>` → `/sparkle:verify` → `/sparkle:close`. A small task with no open design question.
- **Keeps `spec`**: `/sparkle:spec <slug>` → (`/sparkle:design` if flagged) → `/sparkle:build` → `/sparkle:verify` → `/sparkle:close`. `/sparkle:reflect` is an optional deeper look before close.

`/sparkle:go` names the next ready task. Which steps a task keeps or drops is in its feature's `tasks:` graph
(`.sparkle/roadmap/<feat-slug>.md`); its phases and live state are in `.sparkle/tasks/<slug>.md`.

### Where everything else lives

This file stays short by design; detail loads on demand from the files that already own it.

| Topic | Read |
|---|---|
| Where each task stands (done, in progress, ready, blocked) | `${CLAUDE_PLUGIN_ROOT}/scripts/scout-ready.sh` (what `/sparkle:go` reads) |
| What every command does first | `${CLAUDE_PLUGIN_ROOT}/context/preflight.md` |
| Quality dimensions: what each asks, what checks it, its default mode | `${CLAUDE_PLUGIN_ROOT}/context/quality-registry.yaml`; how close the project is to its targets: `/sparkle:go status` |
| Phase gates & reference integrity | `${CLAUDE_PLUGIN_ROOT}/context/phase-gates.md` (+ `context/phase-gates/` sidecars) |
| 12-Factor & observability requirements | `${CLAUDE_PLUGIN_ROOT}/context/observability-requirements.md` |
| Process management for parallel agents | `${CLAUDE_PLUGIN_ROOT}/context/process-management.md` |
| Bash/file-creation/log-preservation discipline | `${CLAUDE_PLUGIN_ROOT}/context/tool-usage-conventions.md` |
| Model selection strategy | `${CLAUDE_PLUGIN_ROOT}/context/model-selection-strategy.md` |
| Agent-rules format & loading | `${CLAUDE_PLUGIN_ROOT}/context/agent-rules-loading.md` |
| Continuous learning (`_learned/` rules) | `/sparkle:verify` (writes the capture) and `/sparkle:close` (where it's implemented) |
| Roadmap CLI reference, version lifecycle | `/sparkle:roadmap` (self-documenting) |
| C4 architecture docs, flags | `/sparkle:c4` (self-documenting) |
| E2E setup, severity rubric | `/sparkle:ignite e2e`, `/sparkle:verify` (self-documenting) |

### Commands

| Command | Purpose |
|---------|---------|
| `/sparkle:go` | Start here. Works out where your work stands and what to run next. |
| `/sparkle:brainstorm` | Talk a rough idea into a design and a graph of tasks that are ready to build |
| `/sparkle:ignite` | Set up Sparkle in this project — its files, git config, optional browser E2E |
| `/sparkle:ignite e2e` | Interview-driven E2E config setup |
| `/sparkle:ignite ux` | Scaffold ux-patterns.md |
| `/sparkle:task` | Fix a bug or make a change — Scout sizes it first, and a small one runs straight through |
| `/sparkle:roadmap` | Track what you're building and when — features, versions, releases |
| `/sparkle:spec` | Write one spec task's specification — its acceptance criteria, tests and phases — and get it approved. No-spec tasks skip this and go straight to `/sparkle:task` |
| `/sparkle:research` | Settle an open question with graded evidence before you commit to an approach. For choosing between approaches, not for recording a decision already made — use `/sparkle:design` for that |
| `/sparkle:design` | Explore a flagged design decision and record which option you chose, and why. For design tasks Scout split out, or a question a plan flagged; for settling an open technical question with outside evidence first, use `/sparkle:research` instead |
| `/sparkle:build` | Write the failing tests, then the code that passes them — one phase per run. For spec tasks; a no-spec task runs through `/sparkle:task` instead |
| `/sparkle:reflect` | Look back at finished work and record what the next task should do differently |
| `/sparkle:close` | Close out the finished task, promote what it taught, and open the PR |
| `/sparkle:verify` | Run the finished work the way a user would — a browser for a web app, the real command for anything else |
| `/sparkle:doctor` | Check git and config health, with a one-line fix for each problem found |
| `/sparkle:c4` | Map the codebase as C4 architecture docs, built up from the code. Safe to re-run. |
| `/sparkle:rules-index` | Rebuild your agent-rules index so dispatched agents pick up recent edits |
