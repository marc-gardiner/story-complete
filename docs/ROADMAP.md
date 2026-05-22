# Story Complete — Roadmap

Active work and phase checklists. For closed principles and foundational decisions, see [PRINCIPLES.md](PRINCIPLES.md). For long-term strategy, domain expansion, and Phases 4–6 detail, see [VISION.md](VISION.md).

---

## Phase Status

| Phase | Name | Status |
|---|---|---|
| 0 | Foundation | ✅ Complete |
| 0.5 | Schema v1.1 + Three Pigs POC | ✅ Complete |
| 1 | Story Taxonomy + Readiness Framework | ✅ Complete |
| 2 | Obsidian Plugin | Planned |
| 3 | Validation Pipeline | **Active** |
| 4 | LLM Authoring Layer | Planned — see VISION.md |
| 5 | Community Plugin | Planned — see VISION.md |
| 6 | Execution Connectors | Planned — see VISION.md |

---

## Near-Term Goals

### 1. Naming and Brand Architecture ✅ DECIDED

- **The product** — **Story Complete**. The only public-facing name. All articles, the GitHub repo URL, and plugin listings use this name.
- **The methodology** — **Narrative State Machine (NSM)**. Internal name only. Intellectual property; not published as a standalone framework name.
- **The harness** — internal middleware. Not a public-facing name. End users interact with Story Complete, not the harness.

**The three-surface offering:**

```
[Author]         →     [Validate]             →     [Export]
Claude plugin         Story Complete Harness        Stakeholder summary
Obsidian plugin       Genre-aware passes            Architecture brief
Standalone app        Layer 1/2/3 checks            UI design brief
                      Universe fixtures             Jira tickets
                                                    Gherkin tests
```

**The governance assistant persona:** Naming deferred until the Claude/Obsidian plugin is closer to shipping. The name should reference authoring or narrative, not governance or validation.

**Open source strategy:** Open source the schema and harness; sell the authoring experience and team collaboration.

**Public presence deliverables:**

| Deliverable | Purpose | Target |
|---|---|---|
| Product name: **Story Complete** ✅ | Single public-facing brand | Decided |
| Tagline: *"If you can't tell a coherent story..."* | Consistent anchor across all posts | Before first article publishes |
| Piece 1: Flat Backlog Problem | Claim-staking: name the failure mode | LinkedIn + Substack |
| Piece 2: What a Story Complete model is | Claim-staking: name the artifact | LinkedIn + Substack |
| Piece 3: Integrity Testing for Products | Claim-staking: name the methodology | LinkedIn + Substack |
| Piece 4: Story Complete as AI Contract | Forward-staking: the destination | LinkedIn + Substack |
| GitHub repository (public) | Permanent URL; working validator; forkable | After Piece 2 publishes |

The GitHub repository is the reference implementation. The articles drive readers to it. The validator is the primary artifact — it gets run, forked, and argued with. A blog post disappears. A CLI with a version number and a commit history does not.

---

### 2. Product Design as the Primary Genre

The `product-spec` genre profile is the flagship. Every other genre is a proof of domain-agnosticism.

**The integration position (decided):** Story Complete produces the validated input. Existing AI harnesses generate the artifacts.

The story graph already encodes everything downstream disciplines need — bounded contexts, event flows, NFR contracts, character emotional states, success and failure states, micro-copy direction. That information belongs in the validated spec graph precisely because it was validated there. Generating architecture briefs, UI design briefs, Jira tickets, or Gherkin suites from a validated universe is an orchestration problem, and existing AI harnesses (Claude Code, Cursor, LangGraph, and equivalents) already solve orchestration better than a bespoke connector would.

Building `module.architecture-brief` or `module.ui-brief` inside Story Complete would mean maintaining a prompt pipeline and an artifact dependency graph on top of the spec dependency graph — two graphs to keep coherent instead of one. The artifact dependency graph between a set of architecture briefs (ordering, relationships, ownership boundaries) is the same structural problem NSM was built to solve for specs. Someone else has already solved it at the harness layer.

**The right investment is making `serialize.py` the best possible handoff surface:**

| Artifact | Produced from | Consumer |
|---|---|---|
| Stakeholder narrative summary | Story + scene prose | PM, exec, customer |
| Architecture brief | Objects, follows_from, rules, owned_by | Engineering lead via AI harness |
| UI design brief | Character states, expected outcomes, location atmosphere, emotional arc | Designer via AI harness |
| Jira epic/story structure | Story → scene → expected outcomes | Delivery team via AI harness |
| Gherkin test suite | Scene preconditions → Given, interaction → When, outcomes → Then | QA via AI harness |
| `eval_result` record | Validation run output | Audit trail |

**Named integration target:** OpenSpec is the primary example of the change-proposal layer that Story Complete's validated graph feeds. OpenSpec proposes what to add or modify next; Story Complete validates whether the whole graph remains satisfiable, covered, and coherent after the change. The `--slice openspec` export (see Goal #3 serialize.py items) makes this composition concrete. The framing for Piece 4: *"OpenSpec tells your AI what to change; Story Complete guarantees the full graph is still sound."*

Story Complete's job is to produce the authoritative, validated input row. The AI harness produces the artifact row. The `--slice` flag on `serialize.py` is the connector — see Goal #3 (serialize.py) for the frontier slicing design.

**Goal #5 (architecture-brief and ui-brief modules) is retired.** The Piece 4 writing narrative shifts accordingly: "Story Complete is the validated contract you feed to your AI harness" — which is a stronger thesis than "Story Complete generates architecture briefs" because it is humble about scope and precise about the irreplaceable part.

---

### 3. Scale and Genre Testing Program

Running the harness only against Three Pigs and Career Compass is insufficient to validate the genre profile system, the coherence model, or the scale claims. Required test universes:

| Universe | Genre | Scale | What it validates |
|---|---|---|---|
| `three-little-pigs` | episodic-comedy | Small (6 scenes) | Cross-story suppression, outcome asymmetry ✅ exists |
| `career-compass` | product-spec | Medium (8–12 scenes) | Full validation pipeline, emotional arc ✅ exists |
| `oss-product-brief` | product-spec | Small (3–5 scenes) | Minimal viable product-spec universe ✅ exists |
| `curse-of-strahd` | game-campaign | Large (30+ scenes, 3+ arcs) | Arc-level coherence, scoped overlay, scale ceiling ✅ exists |
| `requirements-conflict` | contract | Small (4–6 scenes) | Contradicts-as-warning between conflicting requirements, breach scene requirement ✅ exists |
| `issue-triage` | maintenance-service | Medium (8–10 scenes) | branching_outcomes_required, contraindicated fix as contradicts ✅ exists |
| `curriculum-unit` | serialized-drama | Small (5–7 scenes) | prerequisite chains, serialized character development ✅ exists |

**Scale tiers to validate explicitly:**
- **Micro** (1–3 stories, ≤8 scenes): harness runs in <1 second
- **Small** (3–6 stories, 8–20 scenes): harness runs in <5 seconds
- **Medium** (6–15 stories, 20–50 scenes): harness runs in <30 seconds; arc grouping optional
- **Large** (15+ stories, 50+ scenes): arc grouping required; harness runtime is a design constraint

---

### 4. Chronium

Model Chronium as a complete Story Complete universe. Source material and universe files live in `.untracked/` and are excluded from the public repository.

**Why this matters:** This is the first private, large-scale product-spec universe. It validates that Story Complete scales from POC to production product scale, and exercises the `--path` flag on both `validate.py` and `visualize.py` for working with untracked universe material.

- Phase 3 — Full Scene Coverage (planned)

---

### 5. ~~Architecture and UI Design Skill Integration~~ — Retired

**Decision:** `module.architecture-brief` and `module.ui-brief` are not being built inside Story Complete.

Generating a full set of architecture or UI design briefs from a universe requires multiple related artifacts with dependency order between them — that relationship structure is itself an orchestration graph. Existing AI harnesses (Claude Code, Cursor, LangGraph) already solve this problem better than a bespoke connector would. Building these modules inside Story Complete would mean competing with tools that have already won that layer.

**The boundary:** Story Complete produces the validated graph. Existing AI harnesses consume it and generate artifacts. The `--slice` / frontier flag on `serialize.py` is the integration point. See Goal #2 for the full position statement.

---

### 6. Governance Definition of Done

> **A new contributor can follow any precondition chain, identify its satisfying world_change, and understand the character's state at each scene without asking a human.**

This is testable. After any new universe is published, select a scene a first-time reader might arrive at without prior context. Verify that all referenced nodes, character states, and precondition sources are resolvable within two connection hops using only the node files. If they are not, the spec has a gap — not the reviewer.

---

### 7. Narrative Integrity Framework

Four deterministic structural checks derived from narrative theory frameworks (Greimas, Propp, Dramatica, Genette), applied as Pass 3 rules.

| Framework | Relationship governed | What it catches |
|---|---|---|
| **Greimas** | Rule across stories | An NFR that functions as Opponent in one story and Helper in another without a recorded design reason |
| **Propp** | Story sequence + Location transitions | Story journeys that invert narrative order; acquisition locations without value delivery assertion |
| **Dramatica** | Signal × Reaction pairs | A product scene that delivers a score or recommendation with no explanation scene paired to it |
| **Genette** | Scene × Object knowledge | A scene that references an outcome the object does not declare visible |

**Schema additions:** `actant_roles` on rule nodes, `spine_function` on location nodes, `outcome_type` on world_change entries, `exposes` on object nodes.

**New Pass 3 rules (7):** `greimas.undeclared-actant-role` (warn), `greimas.opponent-without-mitigation` (warn), `propp.sequence-violation` (block), `propp.location-transition-violation` (warn), `propp.acquisition-outcome-required` (warn), `cov.signal-reaction-symmetry` (warn), `genette.focalization-violation` (warn).

**Framework responsibility assignment and genre scoping:** See [PRINCIPLES.md](PRINCIPLES.md).

**Complete** — schema additions (A1–A4), integrity rules (B1–B7), node backfill (C1–C5), and test fixtures (D1–D7) all shipped in Phase 3. See CHANGELOG.md for details.

---

### 8. SDD Ecosystem Positioning

**Positioning claim (decided):** Story Complete is a spec-driven development tool differentiated by semantic graph integrity — satisfiability checking, reachability, coverage enforcement, and narrative framework rules — that lightweight SDD tools do not provide. The claim is not "better than OpenSpec"; it is "the validation layer that makes SDD guarantees computable."

**The composition model (decided):** OpenSpec and Story Complete occupy adjacent layers. OpenSpec operates at the change-proposal layer (what to add or modify next, per-capability delta specs). Story Complete operates at the validation layer (is the whole graph still satisfiable, covered, and coherent?). They compose; they do not compete.

**Content and feature decisions evaluated against this claim:**
- Does this feature make graph integrity guarantees more computable? → build it
- Does this feature duplicate what a delta-first SDD tool already does well? → validate instead of replace
- Does this content piece name the failure mode that graph integrity solves? → publish it

---

### 9. Repository Health Backlog

Items surfaced by health checks (2026-05-19, 2026-05-21), ordered by priority.

**Immediate:**
*(All immediate items resolved.)*

**This quarter:**
- [ ] `universes/curse-of-strahd` — promote the 5 stub objects (`object.barovia-roads`, `object.castle-domain`, `object.castle-entrance`, `object.refuge-sought`, `object.village-settlement`) when design is ready

**Deferred (document, do not delete):**
- Arc node type (`arc.` prefix, `arcs/` folder) is in the schema and naming convention table but unused across all five active universes — deferred to Phase 4; LLM authoring layer is the natural introduction point for arc-level planning
- `story.skills-gap-exploration` and `story.career-path-exploration` — stub files exist and are foreshadowed by `story.job-search-journey`; authoring deferred to Phase 1 backlog; Pass 2 WARNs are expected
- `tools/serialize.py` — slice definitions extracted to `tools/_slices.py`, frontier computation to `tools/_frontier.py`; serialize.py is at ~375 lines; no further split needed until next extension

---

## Roadmap Phases

### Phase 0 — Foundation `[complete]`

Story Complete system design and reference implementation for Career Compass. Schema v1.0: node type schema, connection type taxonomy, JSON front matter format, variable interpolation syntax, folder structure as ontology.

### Phase 0.5 — Schema v1.1 and Three Little Pigs POC `[complete]`

Multi-character support (`primary_character`, `secondary_characters`), `condition.` and `eval_result.` node types, `status: stub`, `tags`, `prominence`. Three Little Pigs universe. Deterministic regression test corpus spec (authoring completed in Phase 2).

### Phase 1 — Story Taxonomy and Readiness Framework `[complete]`

INVEST and SPIDR quality gates specified as Pass 3 extensions. Schema v1.2: `world_change[]`, `object.outcomes`, `milestone`, `scene_type`, `story_type`, `universe.` node type with assertion types, `universe.genre` and `nsm/meta.genre-profiles.yaml`, `story.decision_log`, `story.success_criteria`, `scene.expected_outcomes[].telemetry`. Chronological roadmap coherence spec. Schema v1.3: `scene.character_state`, `scene.character_state_after`, `story.emotional_arc`, `nsm/meta.emotion-vocabulary.yaml`.

---

### Future: Universe Design CMS (Post-Phase 6)

*A web-based collaborative authoring environment. Architecture note: the CMS is a markdown editor with git backing, not a database-backed application.*

**Persistence Architecture:**
- **CMS surface** (web UI) reads and writes markdown files
- **Git** (via gh CLI or libgit2) handles concurrency, transactions, history, rollback, blame
- **NSM validator** (Pass 1-3) runs pre-commit; validates before any git write
- **Markdown files** remain the canonical source of truth (version-controlled, portable, human-editable)
- **Derived JSON** (`{universe}.json`) is regenerated post-validation for AI consumption

This avoids the classic persistence problem: instead of asking "how do we handle concurrent writes to a JSON file?", we ask "how do we handle concurrent writes to 200 individual markdown files?" Git already solved this problem. One commit per node edit, branching for workflows, merging for collaboration, full audit trail.

**What this means:**
- No database required (JSON is never written to directly)
- Full version history per node (git log)
- Atomic per-node updates (one file = one transaction)
- Draft/publish via git branches
- Rollback is instant (git revert)
- Conflict resolution is built-in (git merge)
- Multiple editors work simultaneously (git branching)

---

### Infrastructure: Phases 2-3 (Zero OpEx)

**Architecture:** Markdown in GitHub + Obsidian plugin (local-first)

- GitHub hosts public markdown repositories (free)
- Obsidian plugin provides schema validation and graph view locally
- NSM validator runs pre-commit (via git hooks or CI)
- No database required; no infrastructure to manage
- Optional: Obsidian Sync ($8/month) for personal cloud backup
- Optional: GitHub Actions for validation automation (free)

**Cost:** $0-8/month
**Ops burden:** ~1 hour/month (git workflows)

Markdown files remain the source of truth, fully portable, fully version-controlled. Stay here as long as this workflow scales.

---

### Phase 2 — Obsidian Plugin `[planned]`

*First distribution channel. Proof of concept with real users. Priority: ships before Phase 4 — the visualiser is the primary adoption barrier.*

**Wave 1 — ships at Phase 2 (no dependencies):**
- [ ] Node template vault for Obsidian (one template per node type, including condition and eval_result types)
- [ ] Variable rendering plugin (resolves `{{paths}}` on file open)
- [ ] Graph view enhancement: connection type labelling, node type colouring, prominence weight
- [ ] Tag-based filtering in graph view (domain filter, status filter)
- [ ] Hub node pattern: `prominence: hub` flag on story nodes that summarises an entire universe for first-time readers; generated by authoring assistant, not hand-authored
- [ ] Community plugin submission

**Community launch (parallel to plugin submission):**
- [ ] Public reference universe: publish Three Little Pigs + Career Compass as a public showcase
- [ ] "30 minutes to first scene" starter kit: guided authoring path producing a working 3-node universe without reading the full schema
- [ ] Category definition article: "Why Spec-Driven Development Needs a Graph" — **priority-raised: publish before or alongside Phase 2 plugin launch, not gated by Phase 5**; the SDD category is being actively defined by adjacent tools (OpenSpec and equivalents); Story Complete's graph integrity claim must be in the room before the category solidifies
- [ ] Story Complete vs. BDD comparison guide: specific, honest comparison of Story Complete scenes against Gherkin scenarios; target: teams that tried Cucumber and found it brittle
- [ ] Story Complete + OpenSpec composition guide: "OpenSpec tells your AI what to change next; Story Complete tells your AI the full validated state of what exists." Target: teams already using spec-driven development who want satisfiability checking, coverage enforcement, and narrative completeness guarantees on top of their delta-based workflow; framing is composition, not competition

**Wave 2 — ships when Phase 3 (Validation Pipeline) is ready:**
- [ ] Validation results surfaced as inline callouts (Pass 1–3 results per node, without leaving Obsidian)

**Wave 3 — ships when Phase 4 (LLM Authoring Layer) is ready:**
- [ ] LLM authoring assistant accessible from within Obsidian editor

---

### Phase 3 — Validation Pipeline `[active]`

*Make cross-file consistency deterministic. Make validation runnable. Prepare universes for AI consumption.*

**AI-Ready Universe Format:**

Before Phase 4 LLM authoring ships, universes must be serializable to a unified JSON format optimized for AI consumption (see VISION.md "AI-Ready Format" section). This is a compile step, not a persistence mechanism — markdown files remain the source of truth.

- `tools/serialize.py` — **complete**: reads all universe markdown files, parses JSON headers and full prose, builds explicit edge list, outputs `{universe}.json`; flags: `--resolve-templates`, `--compact`, `--format jsonl`, `--slice` (architecture/ui/gherkin/stakeholder), `--path`, `--output`, `--list`.
- [ ] Remove `--frontier` flag from `serialize.py` — encodes a linear append-to-leaf authoring assumption that does not hold for graph editing; protection it provides is redundant with Pass 2 reference resolution; frontier selection in the CMS will be a native concern, not a serializer concern
- [ ] Add `nsm-context export` command — authoring agent context package; replaces `--frontier` as the authoring support primitive; output includes: character state continuity map (last `character_state_after` per character across all authored scenes), satisfiable world state map (all declared `world_change` entries), graph gap analysis (missing nodes, unsatisfied precondition chains, implied-but-undeclared rules, bridging condition candidates, branching story positions), and schema constraints for the node types being authored; sized for system prompt injection
- [ ] `--slice openspec` flag: emit per-capability `spec.md` files in OpenSpec SHALL-statement format derived from `scene.expected_outcomes[]`; one `object.*.md` → one capability spec; makes Story Complete the validated source feeding OpenSpec-format downstream tooling

**Validation layer taxonomy:**

| Layer | Scope | Determinism | Failure signal |
|---|---|---|---|
| **Layer 1 — Graph structural** | Universe-agnostic. Schema conformance, reference resolution, coverage, cycles, variable injection. | Full | "node X, field Y, broken reference Z" |
| **Layer 2 — Universe fixture** | Universe-specific. Named assertions in `universe.` node. | Full | "assertion ID FAILED: subject, field, actual value found" |
| **Layer 3 — Domain logic** | Story-level correctness. Narrative coherence, character consistency. | Auditable (Pass 4) or Full (if encoded in Layer 2) | Pass 4 reasoning output with logged context |

**Pass 1 — Structural (fully deterministic)** — **complete**: JSON schema validation, `pass_threshold` range check, `eval_result` immutability, `contradicts` resolution blocking check. Implemented in `nsm/_pass1.py`.

**Pass 2 — Reference Resolution (fully deterministic)** — **complete** except:
- [ ] `--depth` flag (1–3): controls how many connection levels are resolved in validation context

**Pass 3 — Semantic Graph (fully deterministic)** — precondition satisfiability, reachability, world change closure, circular `follows_from` detection, all coverage checks (object/character/rule/adversarial), INVEST, SPIDR, and cross-story coherence are **complete** (implemented across `_pass3_graph.py`, `_pass3_coverage.py`, `_pass3_invest.py`, `_pass3_spidr.py`, `_pass3_narrative.py`, `_pass3_propp.py`). Remaining:
- DEEP arc health checks — **complete**: `deep.d-stub-at-top` (warn: arc stories at position ≤2 with `status: stub`), `deep.e-unestimateable-arc` (warn: every story in an arc lacks `world_effects`), `deep.p-no-ordering` (warn: no `follows_from` ordering between constituent stories); implemented in `nsm/_pass3_arc.py`; 3 regression fixtures added
- [ ] Reverse spec traversal: given a defect found in implementation or QA, traverse the spec graph in reverse to identify the failing node. Register as `module.spec-root-cause` for prose-described defects (Pass 4); deterministic graph traversal for structured defect reports (Pass 3).
- [ ] `decision_log` prompt: stories with scope-narrowing connections and empty `decision_log` surface as informational

**Genre-aware pass execution:**
- [ ] `scoped_overlay: true` activates tag-based content filtering per `--perspective` flag
- [ ] `--genre-report` flag: emit a table of which checks are active/suppressed for this universe's genre

**Pass 3L2 — Universe Fixture Assertions (fully deterministic)** — **complete**: assertion runner for all types (`all_reference`, `field_unique`, `field_ordered`, `outcome_exists`, `outcome_absent`, `mutual_exclusion`, `complete_cluster`); `--layer2` and `--universe` flags implemented. Implemented in `nsm/_pass3l2.py`.

**Pass 3.5 — Constrained LLM for Prose Preconditions (semi-deterministic)**

For preconditions written as open prose strings that cannot be resolved by field lookup. Runs a constrained LLM call with output format `{ "satisfiable": true/false, "reason": "one sentence", "confidence": "high/medium/low" }`. A `confidence: low` or unstable result is an authoring signal — this precondition should be restructured into `condition.` node or `{ "source", "outcome" }` form.

- [ ] Implement variable resolver: extract all `{{paths}}` from prose, resolve against referenced node files, fail on missing paths
- [ ] Validation CLI: run all passes, report results per node with node ID, field, failure reason
- [ ] Pass 3.5: constrained LLM satisfiability check for prose preconditions; stability detection; restructuring recommendations

**Chronological roadmap coherence (Phase 1 spec — Phase 3 implementation):** `milestone` field on story/scene nodes and `--as-of` flag are **complete**. Remaining:
- [ ] Pass 3 forward coherence check: every scene/story in milestone N has all preconditions satisfiable by world_changes of milestones 1..N
- [ ] Pass 3 orphaning check: flag any node whose precondition becomes unsatisfiable after a milestone deferral
- [ ] Milestone boundary report: machine-readable summary of world state produced, new preconditions introduced, and whether all are satisfied

**Instrumentation registry validation (Pass 3 extension)** — **complete**: `nsm/meta.instrumentation-registry.yaml` authored with 10 Career Compass events; checks T1 (unregistered event), T2 (success-criteria unregistered), T3 (unobservable blocking outcome), T4 (coverage summary) implemented in `nsm/_pass3_telemetry.py`; 2 regression fixtures added; `scene.profile-completion` and `scene.first-match-encounter` backfilled with structured `expected_outcomes`; `story.job-search-journey` backfilled with `success_criteria`.

**CI/CD integration (competitive priority):** GitHub Actions workflow, `--format json` flag, and `pip-audit` are **complete**. Remaining:
- [ ] Pre-commit hook (husky / git hooks): run Pass 1–2 locally before commit; block commit on blocking violations
- [ ] GitLab CI template: equivalent workflow for GitLab-hosted universes

**Python tooling unit tests** — **complete**: `tests/test_node_io.py` (13 tests) and `tests/test_common.py` (39 tests) covering `parse_node`, `load_nodes`, field helpers, milestone logic, and genre overrides. Run with `pytest tests/`.

**Spec import utilities (brownfield entry):**
- [ ] Gherkin import utility: parse `.feature` files and scaffold Story Complete scene nodes from Given/When/Then. `Given` → `preconditions`, `When` → `## The Interaction`, `Then` → `## Expected Outcomes`. Output is draft scenes for author review, not auto-merged nodes.
- [ ] OpenSpec import utility: parse OpenSpec `spec.md` SHALL-statement files and scaffold `object.` nodes with `expected_outcomes[]` derived from requirements; one capability → one object node + one draft scene per SHALL statement; output is draft nodes for author review, not auto-merged

**QUS conflict-free proactive contradiction detection:**
- [ ] `world_change[].sets` — structured key-value field declaring the specific world-state key and value this scene mutation produces (schema addition deferred; target version TBD)
- [ ] Pass 3 check `qus.conflict-free-candidate`: when two scenes declare `world_change[].sets` entries with the same key and conflicting values, emit a warn unless one scene already carries a `contradicts` edge to the other

**Graph delta analysis (`--diff` mode):** *Priority raised — directly addresses the brownfield change-communication gap; reviewer-facing diff output complements `--slice` outputs and closes Story Complete's clearest disadvantage relative to delta-first SDD tools.*
- [ ] Reachability regressions: stories reachable before the change and not after
- [ ] New contradictions introduced: `contradicts` edges that did not exist in the prior state
- [ ] Downstream confidence impact: scenes whose precondition chains pass through a modified scene
- [ ] Coverage regressions: objects or characters that had scene coverage before and do not after

**Phase complete when:** the validation pipeline runs from the command line against all universes, produces a pass/fail report with specific failure locations including instrumentation coverage warnings, and a GitHub Actions workflow file exists that can be dropped into any universe repository.

---

### Infrastructure: Phase 4+ (Minimal OpEx)

**Architecture:** Supabase (managed Postgres) + Web CMS

When multi-user concurrent editing is needed, migrate to managed services:

- **Supabase** (managed Postgres + auth + realtime)
  - Free tier: 2GB DB, 100MB bandwidth (covers Phase 4 indefinitely)
  - Starter tier: $25/month (10GB DB, 250GB bandwidth; covers most teams)
  - Pro tier: $125/month (for scale)
- **Web CMS backend:** FastAPI or Django on serverless (Railway, Render, Fly.io, or similar)
  - Cost: $10-50/month for small teams (pay-as-you-go)
- **Obsidian plugin:** continues to work; users can choose local-first or web CMS
- **Markdown export:** CMS exports to markdown on publish; snapshots committed to GitHub

**Cost trajectory:**
- Phase 4 (small team): $0-25/month (Supabase free tier + serverless)
- Phase 5 (growing): $25-75/month (Supabase starter + backend)
- Phase 5+ (enterprise): $125+/month (Supabase pro, or migrate if cheaper)

**Ops burden:** ~0 hours/month (Supabase is fully managed; serverless is managed)

**Why Supabase over self-hosted Postgres:**
- Zero operational overhead (they manage upgrades, backups, scaling)
- Open source (not vendor lock-in; can migrate to self-hosted later)
- Postgres SQL (portable; same as self-hosted)
- Built-in auth, realtime, storage
- Free tier is generous (covers early teams)
- Total OpEx comparison: $25/month managed << $10-50/month self-hosted + 10 hrs/month ops time

---

### Phase 4 — LLM Authoring Layer `[planned]`

*The authoring assistant. Web CMS with concurrent editing. Pass 4 validation. Try-before-you-buy sandbox. Marketing launch.*

Authoring prompts per node type, Pass 4 reasoning, story review generator, contradiction resolution assistant, Claude plugin, coding agent context export. See [VISION.md](VISION.md) for full spec and module list.

**Infrastructure:**
- [ ] Set up Supabase project (free tier initially)
- [ ] Implement Postgres schema (nodes, edges, audit_log, branches tables)
- [ ] Build web CMS backend (FastAPI or Django)
- [ ] Deploy to serverless (Railway, Render, Fly.io)
- [ ] Implement markdown export pipeline (CMS → markdown → GitHub)
- [ ] Implement branching UI (draft/publish workflows in CMS)
- [ ] Implement BYOK flow: users connect their own Supabase credentials to CMS

**Demo Sandbox (Try-Before-You-Buy):**
- [ ] Create separate demo Supabase project
- [ ] Pre-load with example universes (three-pigs, career-compass)
- [ ] Build sign-up flow: user email → auto-create demo account → CMS access
- [ ] Implement 30-day trial expiration (Supabase auto-deletes after trial)
- [ ] Implement import flow: when user brings own Supabase account, import demo data
- [ ] Build "Upgrade" messaging: "Keep your work — bring your own Supabase account"
- [ ] Cost: $0 (runs on Supabase free tier; they handle cleanup)

**Marketing:**
- [ ] Ship marketing video (3-4 min screencast):
  - Problem statement (30s): "Your product is a graph, not a list"
  - Methodology demo (1 min): character → scene → preconditions → world change
  - Validator in action (1 min): catching precondition mismatch + concurrent editing
  - AI integration (30s): JSON export, feed to Claude for analysis
  - Call-to-action (30s): "Try the sandbox free; no credit card"
- [ ] Post to: Product Hunt, Hacker News, /r/ProductManagement, /r/ObsidianMD
- [ ] Embed on landing page (README or dedicated site)
- [ ] Timing: publish in parallel with CMS launch (Phase 4-5 boundary)

### Phase 5 — Community Plugin `[planned]`

Schema-guided node authoring wizard, inline Pass 1–3 validation, Cytoscape.js universe panel in Obsidian, confidence propagation heatmap. See [VISION.md](VISION.md) for full spec.

### Phase 6 — Execution Connectors `[planned]`

Jira story/scene/outcome sync, Gherkin export, bidirectional status. See [VISION.md](VISION.md) for full spec.
