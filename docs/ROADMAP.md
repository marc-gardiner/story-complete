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

**Testing priority:** `requirements-conflict` first (validates contradicts-as-warning for conflicting product requirements), `issue-triage` second (validates branching_outcomes_required for diagnostic workflows).

---

### 4. Chronium

Model Chronium as a complete Story Complete universe. Source material and universe files live in `.untracked/` and are excluded from the public repository.

**Why this matters:** This is the first private, large-scale product-spec universe. It validates that Story Complete scales from POC to production product scale, and exercises the `--path` flag on both `validate.py` and `visualize.py` for working with untracked universe material.

- Phase 1 — Node Extraction ✅ complete
- Phase 2 — Story Arcs and Anchor Scenes ✅ complete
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

**Phase A — Schema field additions** (additive, non-breaking; no new rules fire)

- [x] A1 — Add `actant_roles` optional field to rule nodes in `nsm/meta.schema.yaml`
- [x] A2 — Add `proppian_spine` block and `spine_function`/`spine_position` annotations to story_type entries in `nsm/meta.story-taxonomy.yaml`
- [x] A2b — Add `spine_function` optional field to location nodes in `nsm/meta.schema.yaml` (depends on A2)
- [x] A3a — Add `outcome_type` vocabulary (signal, explanation, state-change, verification) to `nsm/meta.domain-vocabulary.yaml`
- [x] A3b — Add `outcome_type` optional field to `world_change` item_shape in `nsm/meta.schema.yaml` (depends on A3a)
- [x] A4 — Add `exposes` optional field to object nodes in `nsm/meta.schema.yaml`

**Phase B — Integrity rules** (depend on Phase A; rules begin firing)

- [x] B1 — `greimas.undeclared-actant-role` (Pass 3, warn) — depends on A1; merge freely
- [x] B2 — `greimas.opponent-without-mitigation` (Pass 3, warn) — depends on A1; merge freely
- [x] B4 — `cov.signal-reaction-symmetry` (Pass 3, warn) — depends on A3a, A3b; merge freely
- [x] B5 — `genette.focalization-violation` (Pass 3, warn) — depends on A4; merge freely
- [x] B3b — `propp.location-transition-violation` (Pass 3, warn, narrative only) — depends on A2, A2b, genre tagging; merge after genre tagging is in place
- [x] B3c — `propp.acquisition-outcome-required` (Pass 3, warn, product-story only) — depends on A2, A2b, genre tagging; merge after genre tagging is in place
- [x] B3 — `propp.sequence-violation` (Pass 3, **block**) — depends on A2; **merge last in Phase B** after C2 confirms no existing story violates

**Phase C — Backfill existing universe nodes** (bring live nodes into compliance)

- [x] C1 — Add `actant_roles` to `rule.response-latency`, `rule.data-privacy`, `rule.no-personal-data`, `rule.structural-integrity`
- [x] C2 — Story type audit: corrected 5 Curse of Strahd `story_type` values to registered vocabulary (introduction→onboarding, investigation/alliance-building/artifact-hunt→core-journey, climax→adversarial); upgraded three-pigs wolf-challenge scenes to dual scene_type lists (`["standard", "happy-path"]` / `["standard", "adversarial"]`) per v1.2 additive rule; added `story_type: "core-journey"` to `story.three-pigs-survival`; updated golden fixture to accept two SPIDR D informs (correct — brick-house has 4 preconditions)
- [x] C3 — Add `exposes` to `object.onboarding`
- [x] C4 — Add `outcome_type` to existing `world_change` entries in career-compass scenes (enables B4 deterministic mode)
- [x] C5 — Add `spine_function` to career-compass location nodes per framework assignment table (enables B3b/B3c)

**Phase D — Test fixtures** (extend corpus from 30 to 37; author during Phase A, verify after Phase B active)

- [x] D1 — `test.greimas-undeclared-actant-role` — tests B1
- [x] D2 — `test.greimas-opponent-no-mitigation` — tests B2
- [x] D3 — `test.propp-sequence-violation` — tests B3 (block)
- [x] D4 — `test.signal-reaction-asymmetry` — tests B4
- [x] D5 — `test.genette-focalization-violation` — tests B5
- [x] D6 — `test.propp-location-transition-violation` — tests B3b (narrative universe)
- [x] D7 — `test.propp-acquisition-outcome-required` — tests B3c (product-story universe)

**Sequencing summary**

| Step | File | Depends on | Severity when active |
|---|---|---|---|
| A1 | meta.schema.yaml | — | no rules yet |
| A2 | meta.story-taxonomy.yaml | — | no rules yet |
| A2b | meta.schema.yaml | A2 | no rules yet |
| A3a | meta.domain-vocabulary.yaml | — | no rules yet |
| A3b | meta.schema.yaml | A3a | no rules yet |
| A4 | meta.schema.yaml | — | no rules yet |
| B1 | meta.schema.yaml | A1 | warn |
| B2 | meta.schema.yaml | A1 | warn |
| B4 | meta.story-taxonomy.yaml | A3a, A3b | warn |
| B5 | meta.schema.yaml | A4 | warn |
| B3b | meta.schema.yaml | A2, A2b, genre tagging | warn — narrative only |
| B3c | meta.schema.yaml | A2, A2b, genre tagging | warn — product-story only |
| B3 | meta.story-taxonomy.yaml | A2 | **block** — merge last in Phase B |
| C1 | universes/{name}/rules/*.md | B1, B2 | clears B1/B2 warns |
| C2 | universes/{name}/stories/*.md | B3 | pre-check; clears B3 preconditions |
| C3 | object.onboarding.md | B5 | enables B5 enforcement |
| C4 | universes/{name}/scenes/*.md | B4 | enables B4 deterministic mode |
| C5 | universes/{name}/locations/*.md | B3b, B3c | enables B3b and B3c enforcement |
| D1–D7 | nsm/test/ | B1–B5 active | verifies new rules |

---

### 8. Repository Health Backlog

Items surfaced by health check (2026-05-19), ordered by priority.

**Immediate:**
- [ ] Delete `.untracked/Supebase DB password.txt` — plaintext credential sitting in project directory; rotate the credential if it is in use anywhere and move to a password manager
- [ ] Add `README.md` at project root — a 10-line pointer to `docs/`; GitHub's landing page currently renders nothing useful for new visitors

**This quarter:**
- [ ] `universes/career-compass/stories/story.job-search-journey` — 5 `connections.foreshadows` entries point to story IDs with no corresponding files; confirm IDs match planned stories or stub those stories to convert Pass 2 WARNs to valid stubs
- [ ] `universes/curriculum-unit/stories/story.data-interpretation-lesson` and `story.lesson-remediation` — Pass 3 WARNs on `connections.follows_from`; author missing prerequisite stories or update connections to match existing ones
- [ ] `universes/curse-of-strahd` — backfill `scene_type` on `story.arrival-in-barovia` and `story.assault-on-castle-ravenloft`; promote the 5 stub objects (`object.barovia-roads`, `object.castle-domain`, `object.castle-entrance`, `object.refuge-sought`, `object.village-settlement`) when design is ready
- [ ] Clean `CHANGELOG.md` — remove the empty `[Unreleased]` section or populate it

**Deferred (document, do not delete):**
- Arc node type (`arc.` prefix, `arcs/` folder) is in the schema and naming convention table but unused across all five active universes — document deferred status in VISION.md or scope into a Phase 4 roadmap item
- `tools/serialize.py` is at 446 lines and approaching the 500-line modularization threshold — split output-format logic into a dedicated module when next extended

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
- [ ] Category definition article: "Why Spec-Driven Development Needs a Graph" — timing-sensitive; publish before Phase 5 ships
- [ ] Story Complete vs. BDD comparison guide: specific, honest comparison of Story Complete scenes against Gherkin scenarios; target: teams that tried Cucumber and found it brittle

**Wave 2 — ships when Phase 3 (Validation Pipeline) is ready:**
- [ ] Validation results surfaced as inline callouts (Pass 1–3 results per node, without leaving Obsidian)

**Wave 3 — ships when Phase 4 (LLM Authoring Layer) is ready:**
- [ ] LLM authoring assistant accessible from within Obsidian editor

---

### Phase 3 — Validation Pipeline `[active]`

*Make cross-file consistency deterministic. Make validation runnable. Prepare universes for AI consumption.*

**AI-Ready Universe Format:**

Before Phase 4 LLM authoring ships, universes must be serializable to a unified JSON format optimized for AI consumption (see VISION.md "AI-Ready Format" section). This is a compile step, not a persistence mechanism — markdown files remain the source of truth.

- [ ] Implement `tools/serialize.py`
  - [ ] Reads all `.md` files from a universe directory
  - [ ] Parses JSON headers and full prose (not truncated)
  - [ ] Builds explicit edge list (from scattered `connections` fields)
  - [ ] Optionally resolves template variables (`{{scope.field}}`)
  - [ ] Parses prose sections (Setup, Expected Outcomes, World Change, etc.)
  - [ ] Outputs single `{universe}.json` (~1.2MB for medium universes)
  - [ ] Supports `--resolve-templates`, `--compact`, `--format jsonl` options
  - [ ] `--slice <type>` flag — emits a context-optimized subset for a specific downstream consumer rather than the full graph (e.g., `--slice architecture` = objects + rules + edges only; `--slice ui` = scenes + character states + location atmosphere; `--slice gherkin` = scene preconditions + interactions + expected outcomes)
  - [ ] `--frontier` flag — local-file approximation: emits stub nodes whose immediate dependencies are non-stub. Useful for CLI workflows against markdown universes. **CMS note:** in the Postgres-backed CMS, "unpublished" is a first-class database query (`published_at IS NULL`) and the CMS will own frontier selection natively — no file-status inference required. The `--frontier` flag is a pre-CMS convenience; the real implementation is a CMS-era requirement.
- [ ] Integrate into validation pipeline: regenerate JSON after successful Pass 3 (or manually via CLI)
- [ ] Add `nsm-context export` command for coding agents (flattened, dereferenced universe for system prompt injection)

**Validation layer taxonomy:**

| Layer | Scope | Determinism | Failure signal |
|---|---|---|---|
| **Layer 1 — Graph structural** | Universe-agnostic. Schema conformance, reference resolution, coverage, cycles, variable injection. | Full | "node X, field Y, broken reference Z" |
| **Layer 2 — Universe fixture** | Universe-specific. Named assertions in `universe.` node. | Full | "assertion ID FAILED: subject, field, actual value found" |
| **Layer 3 — Domain logic** | Story-level correctness. Narrative coherence, character consistency. | Auditable (Pass 4) or Full (if encoded in Layer 2) | Pass 4 reasoning output with logged context |

**Pass 1 — Structural (fully deterministic)**
- [ ] JSON schema validation: every node's JSON header conforms to its type schema
- [ ] `pass_threshold` range check: float between 0.0 and 1.0
- [ ] `eval_result` immutability: `eval_result` nodes have no edit history after initial creation (checked via git blame)
- [ ] `contradicts` resolution check: any scene with a `contradicts` connection and no `resolution_note` field is a blocking failure

**Pass 2 — Reference Resolution (fully deterministic)**
- [ ] Node ID resolution: every string ID in any `connections` block resolves to an existing file
- [ ] Outcome reference resolution: every `{ "source": "X", "outcome": "Y" }` precondition resolves — `object.X.outcomes["Y"]` or `scene.X.world_change[].outcome == "Y"` exists
- [ ] `condition.` node satisfiability: every `condition.satisfied_by` and `condition.required_by` entry resolves to an existing scene
- [ ] `eval_result` orphan check: every `eval_result.scene_id` resolves to an existing scene node
- [ ] `--depth` flag (1–3): controls how many connection levels are resolved in validation context

**Pass 3 — Semantic Graph (fully deterministic)**
- [ ] Precondition satisfiability (structured): for every `{ "source", "outcome" }` precondition, verify the outcome exists via direct field lookup
- [ ] Precondition reachability: for every scene in a story, verify an inbound `follows_from` path exists from the story's entry condition
- [ ] World change closure: for every `world_change[].closes` entry, verify the named condition appears in a downstream scene
- [ ] Circular `follows_from` detection: DFS cycle check on the full follows_from graph
- [ ] Coverage checks:
  - [ ] Every `object.` node has ≥1 scene in `connections.scenes`
  - [ ] Every `character.` node appears in ≥1 story
  - [ ] Every `rule.` is referenced by ≥1 scene's `rules_in_effect`
  - [ ] Every `object.` with ≥1 happy-path scene also has ≥1 adversarial scene (warning, not block)
- [ ] INVEST compliance check
- [ ] SPIDR sizing signal computation
- [ ] DEEP arc health checks:
  - [ ] `deep.d-stub-at-top` — warn: arc stories at position ≤2 with `status: stub`
  - [ ] `deep.e-unestimateable-arc` — warn: every story in an arc lacks `world_effects`
  - [ ] `deep.p-no-ordering` — warn: arc node declares no `follows_from` ordering between constituent stories
- [~] QUS `problem-oriented` vocabulary check: implemented and subsequently **removed** as unenforceable — a hardcoded prohibited-term list creates false confidence rather than real enforcement (an incomplete list silently passes novel implementation terms). The QUS problem-oriented criterion remains an authoring expectation, but is no longer enforced by a deterministic lint.
- [ ] Reverse spec traversal: given a defect found in implementation or QA, traverse the spec graph in reverse to identify the failing node. Register as `module.spec-root-cause` for prose-described defects (Pass 4); deterministic graph traversal for structured defect reports (Pass 3).
- [ ] `decision_log` prompt: stories with scope-narrowing connections and empty `decision_log` surface as informational
- [ ] Cross-story coherence (`continuous` universes only):
  - [ ] For each pair of stories sharing a character or object, verify no story's entry conditions are permanently closed by a prior story's `world_change[].closes`
  - [ ] Flag stories whose entry conditions require world state that no other story in the universe produces
  - [ ] Suppress all cross-story checks when genre profile declares `cross_story_coherence: suppressed`

**Genre-aware pass execution:**
- [x] On validation start: load `universe.genre`, resolve profile from `nsm/meta.genre-profiles.yaml`
- [x] Apply profile check overrides before running any pass — `blocking` / `warning` / `suppressed` per check
- [x] `branching_outcomes_required: true` in genre profile activates a Pass 3 check: every scene with a rule threshold or multi-path precondition must declare ≥2 outcomes in `world_change[]`
- [ ] `scoped_overlay: true` activates tag-based content filtering per `--perspective` flag
- [x] Unknown genre profile name is a blocking Pass 1 error
- [ ] `--genre-report` flag: emit a table of which checks are active/suppressed for this universe's genre

**Pass 3L2 — Universe Fixture Assertions (fully deterministic)**

Runs after Pass 3. Loads the `universe.` node. Executes each assertion in `assertions[]` against live node files. Reports failures by assertion ID with nodes, fields, and actual values.

- [x] Implement Pass 3L2: universe fixture assertion runner
- [x] Author `universes/career-compass/universe.career-compass.md` — Career Compass domain invariants
- [x] Author `universes/three-pigs/universe.three-pigs.md` — Three Pigs structural progression and outcome asymmetry
- [ ] Validation CLI: `--layer2` flag to run Pass 3L2 only; `--universe` flag to target a specific universe

**Pass 3.5 — Constrained LLM for Prose Preconditions (semi-deterministic)**

For preconditions written as open prose strings that cannot be resolved by field lookup. Runs a constrained LLM call with output format `{ "satisfiable": true/false, "reason": "one sentence", "confidence": "high/medium/low" }`. A `confidence: low` or unstable result is an authoring signal — this precondition should be restructured into `condition.` node or `{ "source", "outcome" }` form.

- [ ] Implement variable resolver: extract all `{{paths}}` from prose, resolve against referenced node files, fail on missing paths
- [ ] Validation CLI: run all passes, report results per node with node ID, field, failure reason
- [ ] Pass 3.5: constrained LLM satisfiability check for prose preconditions; stability detection; restructuring recommendations

**Chronological roadmap coherence (Phase 1 spec — Phase 3 implementation):**
- [x] `--as-of <milestone>` flag: simulate world state at a given milestone
- [ ] Pass 3 forward coherence check: every scene/story in milestone N has all preconditions satisfiable by world_changes of milestones 1..N
- [ ] Pass 3 orphaning check: flag any node whose precondition becomes unsatisfiable after a milestone deferral
- [ ] Milestone boundary report: machine-readable summary of world state produced, new preconditions introduced, and whether all are satisfied
- [ ] `milestone` field added to node schema (story and scene)

**Instrumentation registry validation (Pass 3 extension):**
- [ ] Author `nsm/meta.instrumentation-registry.yaml` — event registry for Career Compass universe
- [ ] Pass 3 check: every `telemetry.event` referenced in scene expected_outcomes resolves to a registered event
- [ ] Pass 3 check: every story `success_criteria` entry with `measurement: telemetry` references a registered event
- [ ] Pass 3 warning: expected outcomes without a `telemetry` binding are flagged as unobservable
- [ ] Pass 3 report: coverage summary — proportion of blocking outcomes with telemetry bindings

**CI/CD integration (competitive priority):**
- [ ] GitHub Actions workflow: run all validation passes on PR; fail PR on any Pass 2/3 blocking violation; post structured validation report as PR comment
- [ ] Add `pip-audit -r tools/requirements.txt` to GitHub Actions workflow — one dependency (PyYAML); no known CVEs but supply-chain audit must be automated, not manual
- [ ] Pre-commit hook (husky / git hooks): run Pass 1–2 locally before commit; block commit on blocking violations
- [ ] GitLab CI template: equivalent workflow for GitLab-hosted universes
- [ ] `--format` flag: machine-readable JSON output for downstream tooling

**Python tooling unit tests:**
- [ ] Add `pytest` unit test suite for `nsm/_common.py` and `nsm/_node_io.py` — the 57-fixture corpus tests the validator as a black box; utility functions (node IO, ID resolution, graph traversal) need isolated tests so a regression in a helper fails a targeted unit test rather than a fixture assertion

**Convert from Gherkin:**
- [ ] Gherkin import utility: parse `.feature` files and scaffold Story Complete scene nodes from Given/When/Then. `Given` → `preconditions`, `When` → `## The Interaction`, `Then` → `## Expected Outcomes`. Output is draft scenes for author review, not auto-merged nodes.

**QUS conflict-free proactive contradiction detection:**
- [ ] `world_change[].sets` — structured key-value field declaring the specific world-state key and value this scene mutation produces (schema addition deferred; target version TBD)
- [ ] Pass 3 check `qus.conflict-free-candidate`: when two scenes declare `world_change[].sets` entries with the same key and conflicting values, emit a warn unless one scene already carries a `contradicts` edge to the other

**Graph delta analysis (`--diff` mode):**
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
