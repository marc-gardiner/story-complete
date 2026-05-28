# Story Complete — Roadmap

Active work and phase checklists. For closed principles and foundational decisions, see [PRINCIPLES.md](PRINCIPLES.md). For long-term strategy and domain expansion, see [VISION.md](VISION.md).

---

## Product Direction

Story Complete is a **validation service**. It does not provide an authoring tool — users already have one (Claude, Cursor, VS Code, plain markdown). The lowest-friction offer is an MCP server that validates what they are already authoring, in the tool they are already using, without requiring any behaviour change.

**The architecture:**
- Schema is open source — tells users what to author; the adoption channel
- Validator passes are server-side — the business logic; the moat
- MCP server is the only external interface — local (free) for development, hosted (paid) for teams and CI

**Retired:**
- Obsidian Plugin — users have authoring tools; building another one is the wrong bet
- Web CMS — same reason
- Community Plugin — same reason
- Pre-commit hook — ships the validator logic to the user's machine; conflicts with server-side moat
- Authoring Change Set Model — scaffold.py and the proposal loop are the user's harness's responsibility, not Story Complete's

---

## Phase Status

| Phase | Name | Status |
|---|---|---|
| 0 | Foundation | ✅ Complete |
| 0.5 | Schema v1.1 + Three Pigs POC | ✅ Complete |
| 1 | Story Taxonomy + Readiness Framework | ✅ Complete |
| 3 | Validation Pipeline | ✅ Complete |
| 4 | Hosted Validation Service | **Active** |
| 5 | Marionette | Planned |
| 6 | Execution Connectors | Planned |

---

## Active Priority Stack

*Decision dependencies — top to bottom. Each item must be resolved before the next can be fully unblocked.*

| Priority | Item | Type | Dependency |
|---|---|---|---|
| **1** | Product Pass ROI gate (Goal #12) | **Decide** | First cash-out is Supabase provisioning; this decision must precede it |
| **2** | Supabase provisioning (Goal #10) | **Provision** | Unblocks deploy pipeline and first hosted E2E test |
| **3** | Fly.io provisioning + GitHub Actions deploy pipeline (Goal #10) | **Build** | Requires Supabase operational |
| **4** | Story Complete GitHub Action — primary distribution channel (Goal #10) | **Build** | Requires hosted service live |
| **5** | Universe Management Portal (Goal #11) | **Build** | Requires hosted service live; enables self-service signup |
| **6** | Public presence: domain + landing page | **Build** | Gate before external users; see Production Infrastructure section |
| **7** | Marionette arms (Goal #9) | **Build** | Requires portal + paid tier gate wired up |

---

## Repository Health

*Constant priority — reviewed on every PR cycle, not deferred to a scheduled pass.*

**This quarter:**
- [ ] `universes/curse-of-strahd` — promote the 5 stub objects (`object.barovia-roads`, `object.castle-domain`, `object.castle-entrance`, `object.refuge-sought`, `object.village-settlement`) when design is ready

**Deferred:**
- Arc node type (`arc.` prefix, `arcs/` folder) is in the schema and naming convention table but unused — deferred to Phase 5; natural introduction point is Marionette arc-level conformance checking
- `tools/serialize.py` — at ~375 lines; no further split needed until next extension

---

## Near-Term Goals

*Goals are numbered as stable identifiers, not priority ranks. Current sequencing is in the Active Priority Stack above. Goals 10–12 are the immediate Phase 4 work; all others are subsequent.*

### 0. Promote All 16 GAP Rules to ACTIVE `[next immediate priority]`

16 business rules in `docs/BUSINESS-RULES.md` have Status: GAP — each is defined in an authoritative source but lacks a validator check, a dedicated fixture, or both. This goal promotes all of them to ACTIVE.

**Pre-work completed (this session):**
- Full audit of all 16 GAP rules, their categories, and universe impact
- Identified 15 active stories missing `threshold` or `resolution` scene types
- Identified 14 `condition.*` nodes in `curse-of-strahd` with empty `satisfied_by`
- Identified 63 emotional terms in use that are absent from `meta.emotion-vocabulary.yaml`
- Confirmed 0 stories missing `world_effects` (BR-IV4 is a code-only fix)
- Confirmed no current universe has `interlude` in a middle position (BR-I12 is a new safeguard)
- **BR-S12 decision:** DEPRECATED — inverse direction already enforced by BR-N7 (Genette focalization)
- **BR-S10/BR-I14 and BR-S11/BR-I16:** consolidate each duplicate pair into a single check

**Work items:**

#### A. Validator implementation (new checks in `nsm/`)

| Check | File | Rule(s) |
|---|---|---|
| `_p1_check_character_gate` — warn if `character_gate` contains a node ID | `_pass1.py` | BR-S8 |
| `_p3_check_character_state_completeness` — warn if `character_state` declared but `character_state_after` absent | `_pass3_graph.py` | BR-I14 (consolidates BR-S10) |
| `_p3_check_emotional_vocabulary` — warn if `character_state.emotional` not in `meta.emotion-vocabulary.yaml` | `_pass3_graph.py` or `_pass1.py` | BR-I16 (consolidates BR-S11) |
| `_p3_check_object_adversarial_coverage` — warn if object has no adversarial scene | `_pass3_coverage.py` | BR-I6 |
| `_p3_check_world_change_on_typed_source` — warn if scene is typed-precondition source but declares no `world_change` | `_pass3_graph.py` | BR-I9 |
| `_p3_check_story_has_threshold_scene` — block if story has no scene with `scene_type: threshold` | `_pass3_graph.py` | BR-I10 |
| `_p3_check_story_has_resolution_scene` — block if story has no scene with `scene_type: resolution` | `_pass3_graph.py` | BR-I11 |
| `_p3_check_interlude_at_boundaries` — warn if interlude scene appears in middle of story's `scenes[]` | `_pass3_graph.py` | BR-I12 |
| `_p3_check_condition_satisfiability` — block if condition node declares no `satisfied_by` scenes | `_pass3_graph.py` | BR-I13 |
| `_p3_check_emotional_arc_has_character_state` — warn if story declares `emotional_arc` but a scene lacks `character_state` | `_pass3_graph.py` | BR-I15 |
| Fix `_p3_check_invest` — also warn when `world_effects` is completely absent (not just present-but-empty) | `_pass3_invest.py` | BR-IV4 |
| `_p3_check_contrasts_with_shared_elements` — warn if `contrasts_with` pair shares fewer than 2 of character/location/object | `_pass3_graph.py` | BR-C3 |
| `_p3_check_parallel_follows_from_coexist` — warn if same pair has both `runs_parallel_to` and `follows_from` | `_pass3_graph.py` | BR-C4 |
| Wire all new checks into `run_pass3()` | `_pass3.py` | — |

#### B. Test fixtures (one per new check)

| Fixture | Rule(s) |
|---|---|
| `test.character-gate-id-ref` | BR-S8 |
| `test.character-state-missing-after` | BR-I14 |
| `test.emotional-vocabulary-invalid-term` | BR-I16 |
| `test.object-no-adversarial-scene` | BR-I6 |
| `test.world-change-missing-on-source` | BR-I9 |
| `test.story-no-threshold-scene` | BR-I10 |
| `test.story-no-resolution-scene` | BR-I11 |
| `test.interlude-at-middle` | BR-I12 |
| `test.condition-no-satisfied-by` | BR-I13 |
| `test.emotional-arc-no-character-state` | BR-I15 |
| `test.invest-e-no-world-effects-absent` | BR-IV4 |
| `test.contrasts-with-insufficient-shared` | BR-C3 |
| `test.parallel-and-follows-from-coexist` | BR-C4 |

#### C. Expand emotion vocabulary (`nsm/meta.emotion-vocabulary.yaml`)

63 terms currently in use across all universes are absent from the vocabulary. Add them before implementing the vocabulary check, or the check will emit 264 warnings on day one. Terms include: `accomplished`, `alarmed`, `alert`, `aligned`, `apprehensive`, `attentive`, `awed`, `calculating`, `calibrated`, `cautious`, `cautiously-committed`, `cautiously-hopeful`, `cautiously optimistic`, `committed`, `conflicted`, `desperate`, `determined`, `disturbed`, `drained`, `dread`, `engaged`, `exhausted`, `expanded`, `expectant`, `focused`, `grim`, `grim-satisfaction`, `grounded`, `heavy`, `horror`, `impatient`, `intrigued`, `measuring`, `neutral`, `oriented`, `panicked`, `prepared`, `purposeful`, `reassured`, `resigned`, `resolute`, `resolved`, `reverent`, `shaken`, `sobered`, `somber`, `spent`, `surprised`, `suspicious`, `sympathetic`, `tempted`, `tense`, `triumphant`, `uncertain`, `uneasy`, `unsettled`, `urgent`, `waiting`, `wary`, `watchful`, `weary`.

#### D. Backfill `threshold` / `resolution` scene types in 15 active stories

**career-compass (6 stories):**

| Story | Scene | Change |
|---|---|---|
| `story.account-creation` | `scene.initial-landing` | `happy-path` → `["resolution", "happy-path"]` |
| `story.applying-to-a-match` | `scene.saving-a-result` | `resolution` → `["threshold", "resolution"]` |
| `story.career-path-exploration` | `scene.match-explanation-review` | `happy-path` → `["threshold", "happy-path"]` |
| `story.career-path-exploration` | `scene.career-path-discovery` | `happy-path` → `["resolution", "happy-path"]` |
| `story.return-visit-job-search` | `scene.return-visit-search` | `happy-path` → `["threshold", "happy-path", "resolution"]` |
| `story.skills-gap-exploration` | `scene.match-explanation-review` | already handled above |
| `story.skills-gap-exploration` | `scene.profile-improvement-prompt` | `happy-path` → `["resolution", "happy-path"]` |
| `story.sparse-profile-journey` | `scene.profile-improvement-prompt` | already handled above |

Note: `scene.match-explanation-review` and `scene.profile-improvement-prompt` appear in multiple stories — one edit fixes multiple stories.

**curse-of-strahd (4 stories):**

| Story | Scene | Change |
|---|---|---|
| `story.arrival-in-barovia` | `scene.departure-to-vallaki` | `["interlude", "happy-path"]` → `["interlude", "happy-path", "resolution"]` |
| `story.festival-of-the-blazing-sun` | `scene.festival-of-blazing-sun` | `["resolution", "happy-path"]` → `["threshold", "resolution", "happy-path"]` |
| `story.van-richten-unmasked` | `scene.rictavio-at-blue-water-inn` | `standard` → `["threshold", "standard"]` |
| `story.werewolf-den` | `scene.lake-zarovich-crossing` | `interlude` → `["threshold", "interlude"]` |

**plausible (1 story):**

| Story | Scene | Change |
|---|---|---|
| `story.first-week-with-plausible` | `scene.reading-the-dashboard` | `happy-path` → `["resolution", "happy-path"]` |

**story-complete (4 stories):**

| Story | Scene | Change |
|---|---|---|
| `story.ai-assisted-authoring` | `scene.node-drafted-with-ai` | `["threshold", "happy-path"]` → `["threshold", "happy-path", "resolution"]` |
| `story.contradiction-resolution` | `scene.contradiction-flagged` | `["standard", "adversarial"]` → `["threshold", "standard", "adversarial"]` |
| `story.delivery-export` | `scene.gherkin-exported` | `["threshold", "happy-path"]` → `["threshold", "happy-path", "resolution"]` |
| `story.plugin-assisted-authoring` | `scene.spec-validated-in-obsidian` | `["threshold", "happy-path"]` → `["threshold", "happy-path", "resolution"]` |

#### E. Add `satisfied_by` connections to 14 `curse-of-strahd` condition nodes

BR-I13 blocks any condition node with empty `satisfied_by`. All 14 condition nodes in `curse-of-strahd` currently have `satisfied_by: []`. Read each condition node and the scene graph to identify the producing scene, then add the connection. Conditions: `condition.all-artifacts-held`, `condition.amber-temple-accessed`, `condition.bones-returned`, `condition.bones-stolen`, `condition.dragon-skull-restored`, `condition.holy-symbol-location-known`, `condition.ireena-escorted-safely`, `condition.key-ally-identified`, `condition.strahd-invitation-received`, `condition.sunsword-location-known`, `condition.tome-location-known`, `condition.vallaki-journey-begun`, `condition.vallaki-political-crisis`, `condition.winery-restored`.

#### F. Mark BR-S12 DEPRECATED in `docs/BUSINESS-RULES.md`

Change Status from `GAP` to `DEPRECATED`. Reason: the inverse direction (scene precondition references outcome not in `object.exposes`) is already enforced by BR-N7 (Genette focalization). Implementing the forward direction (object.exposes must be a subset of outcomes{}) duplicates the same integrity guarantee with additional false-positive risk.

#### G. Update `docs/BUSINESS-RULES.md`

Update Status column for all 15 promoted rules (BR-S8, BR-I14, BR-I16, BR-I6, BR-I9, BR-I10, BR-I11, BR-I12, BR-I13, BR-I15, BR-IV4, BR-C3, BR-C4) from `GAP` → `ACTIVE`. Update Fixture column for each. Update Gap Summary table: remove the 15 promoted rules, update the note about BR-I10/I11/I13 blocking rules. Add BR-S12 as `DEPRECATED`. Consolidate BR-S10→BR-I14 and BR-S11→BR-I16 in catalog text.

---

### 1. Naming and Brand Architecture ✅ DECIDED

- **The product** — **Story Complete**. The only public-facing name.
- **The methodology** — **Narrative State Machine (NSM)**. Internal IP; not published as a standalone framework name.
- **Open source strategy** — open source the schema; keep the validator server-side.

**Content pipeline:**

| Deliverable | Purpose | Target |
|---|---|---|
| Tagline: *"If you can't tell a coherent story..."* | Consistent anchor across all posts | Before first article publishes |
| Piece 1: Flat Backlog Problem | Claim-staking: name the failure mode | LinkedIn + Substack |
| Piece 2: What a Story Complete model is | Claim-staking: name the artifact | LinkedIn + Substack |
| Piece 3: Integrity Testing for Products | Claim-staking: name the methodology | LinkedIn + Substack |
| Piece 4: Story Complete as AI Contract | Forward-staking: the destination | LinkedIn + Substack |

The GitHub repository is the reference implementation. The articles drive readers to it. The validator is the primary artifact.

---

### 2. Validation as the Product

Story Complete validates. Users author in whatever they already use. The MCP server is the only interface that matters.

**The handoff surface (`serialize.py`) is the export primitive:**

| Artifact | Produced from | Consumer |
|---|---|---|
| Stakeholder narrative summary | Story + scene prose | PM, exec, customer |
| Architecture brief | Objects, follows_from, rules, owned_by | Engineering lead via AI harness |
| UI design brief | Character states, expected outcomes, location atmosphere | Designer via AI harness |
| Jira epic/story structure | Story → scene → expected outcomes | Delivery team via AI harness |
| Gherkin test suite | Scene preconditions → Given/When/Then | QA via AI harness |
| `eval_result` record | Validation run output | Audit trail |

**Named integration target:** OpenSpec is the primary example of the change-proposal layer that Story Complete's validated graph feeds. OpenSpec proposes what to add or modify next; Story Complete validates whether the whole graph remains satisfiable, covered, and coherent after the change. See **Ecosystem Integrations** for the `--slice openspec` implementation.

---

### 3. Scale and Genre Testing Program

Running the harness only against Three Pigs and Career Compass is insufficient to validate the genre profile system, the coherence model, or the scale claims. Required test universes:

| Universe | Genre | Scale | What it validates |
|---|---|---|---|
| `three-little-pigs` | episodic-comedy | Small (6 scenes) | Cross-story suppression, outcome asymmetry ✅ exists |
| `career-compass` | product-spec | Medium (8–12 scenes) | Full validation pipeline, emotional arc ✅ exists |
| `oss-product-brief` | product-spec | Small (3–5 scenes) | Minimal viable product-spec universe ✅ exists |
| `curse-of-strahd` | game-campaign | Large (30+ scenes, 3+ arcs) | Arc-level coherence, scoped overlay, scale ceiling ✅ exists |
| `requirements-conflict` | contract | Small (4–6 scenes) | Contradicts-as-warning, breach scene requirement ✅ exists |
| `issue-triage` | maintenance-service | Medium (8–10 scenes) | branching_outcomes_required, contraindicated fix ✅ exists |
| `curriculum-unit` | serialized-drama | Small (5–7 scenes) | Prerequisite chains, serialized character development ✅ exists |

**Scale tiers to validate explicitly:**
- **Micro** (1–3 stories, ≤8 scenes): harness runs in <1 second
- **Small** (3–6 stories, 8–20 scenes): harness runs in <5 seconds
- **Medium** (6–15 stories, 20–50 scenes): harness runs in <30 seconds
- **Large** (15+ stories, 50+ scenes): arc grouping required; harness runtime is a design constraint

---

### 3b. OSS PRD Testing Program `[planned]`

**The thesis:** Public product requirement documents for real open source projects can be ingested into Story Complete and validated. The incoherence the validator surfaces is almost certainly upstream of downstream product defects. Demonstrating this on public documents creates a concrete, falsifiable value proposition.

**Two goals in parallel:**
1. **Platform stress test** — does the validator handle real, messy, non-NSM-authored requirements without false-pass results?
2. **Value proposition demonstration** — can we find a documented product defect and trace it to an incoherence Story Complete would have caught at spec time?

**Candidate OSS sources:**

| Repo | Why it's useful | Spec format |
|---|---|---|
| `supabase/rfcs` | Formal RFC process; contradictions between RFCs are findable | Markdown RFCs |
| `calcom/cal.com` | Feature requests contain informal PRDs; shipped features have known UX confusion | GitHub issue PRDs |
| `PostHog/posthog` | Detailed specs in GitHub discussions; product has pivoted leaving orphaned intent | GitHub discussions + design docs |
| `planetscale/discussion` | Strong NFR content mapping directly to `rule.` nodes | GitHub discussions |

**Program phases:**
- [ ] Select one candidate; manually author a minimal NSM universe from its public PRD; validate; document what the validator surfaces
- [ ] Identify one shipped user-facing issue that traces to a spec incoherence the validator would have caught
- [ ] Write the case study: "We ingested the public spec for X. The validator found Y. Here is the product defect that shipped downstream." Publish tied to Piece 1 (Flat Backlog Problem)
- [ ] Extend the Gherkin Bridge importer to handle OpenSpec and GitHub issue PRD formats as a second ingestion path
- [ ] Build a repeatable ingestion template: `templates/oss-prd-import.md` — a structured prompt mapping informal PRD prose to NSM node fields

**What success looks like:** At least two case studies published before Phase 4 hosted service launch. Each ends with a reference universe in `universes/` under the program's tag.

---

### 4. Chronium

Model Chronium as a complete Story Complete universe. Source material and universe files live in `.untracked/` and are excluded from the public repository.

**Why this matters:** First private, large-scale product-spec universe. Validates that Story Complete scales from POC to production scale, and exercises `--path` on both `validate.py` and `visualize.py` for untracked universe material.

- Phase 3 — Full Scene Coverage (planned)

---

### 5. Scene Type Coverage Role — Schema Compliance Improvement

The `scene_type` taxonomy was changed in schema v1.2 (commit `dadeb15`, May 12 2026) to introduce structural position labels (`threshold`, `standard`, `interlude`, `resolution`). All active universes satisfy INVEST V and T today via compound `scene_type` arrays (e.g. `["resolution", "happy-path"]`), so the checks are not broken. However, the convention is undocumented and unsupported by schema: the INVEST checks rely on semantic labels (`happy-path`, `adversarial`) that are no longer in the taxonomy spec. The proper long-term fix is to add an explicit `coverage_role` field so INVEST checks are schema-compliant and not convention-dependent.

| Component | Current State |
|---|---|
| `nsm/meta.story-taxonomy.yaml` v1.2+ | Structural labels only — correct; semantic labels used as compound values by convention |
| `nsm/_pass3_invest.py` | Checks `happy-path` / `adversarial` in scene_type — works via convention; not schema-compliant |
| `nsm/meta.invest-gate.yaml` | Conditions reference semantic `scene_type` values; accurate in practice, not schema-compliant |
| `docs/AUTHORING.md` lines 102–103 | Lists structural labels, then says "Missing adversarial coverage" — self-contradictory |

**Forward fix — add `coverage_role` as an optional additive field:**

- [ ] Add `coverage_role` to `nsm/meta.schema.yaml` as an optional scene field — allowed values: `happy-path | adversarial | edge-case | discovery | decision`
- [ ] Update `nsm/_pass3_invest.py`: INVEST V checks `coverage_role: happy-path`; INVEST T checks `coverage_role: adversarial`; `scene_type` structural checks remain unchanged
- [ ] Update `nsm/meta.invest-gate.yaml`: rewrite check conditions to reference `coverage_role` instead of `scene_type`
- [ ] Add `happy_path_required` to `check_override_keys` registry in `nsm/meta.genre-profiles.yaml` (parity with existing `adversarial_scene_required`)
- [ ] Migrate career-compass scenes: remove stale `scene_type: happy-path / adversarial` values; add equivalent `coverage_role` field
- [ ] Update `docs/AUTHORING.md` and `docs/README.md` to document `coverage_role` and remove contradictions
- [ ] Add regression fixtures: one passing (scene with `coverage_role: adversarial` satisfies INVEST T) and one failing (no `coverage_role` in story, genre requires it)

**Note:** BR-IV2 and BR-IV6 are now classified ACTIVE (not SEV-1). This goal upgrades them from convention-based to schema-compliant, which is required before any universe authored strictly with structural-only `scene_type` values can satisfy INVEST checks.

---

### 6. Governance Definition of Done

> **A new contributor can follow any precondition chain, identify its satisfying world_change, and understand the character's state at each scene without asking a human.**

This is testable. After any new universe is published, select a scene a first-time reader might arrive at without prior context. Verify that all referenced nodes, character states, and precondition sources are resolvable within two connection hops using only the node files.

---

### 7. Narrative Integrity Framework ✅ Complete

Four deterministic structural checks derived from narrative theory frameworks (Greimas, Propp, Dramatica, Genette), applied as Pass 3 rules. Schema additions (A1–A4), integrity rules (B1–B7), node backfill (C1–C5), and test fixtures (D1–D7) all shipped in Phase 3. See CHANGELOG.md for details.

---

### 8. SDD Ecosystem Positioning

**Positioning claim (decided):** Story Complete is a spec-driven development tool differentiated by semantic graph integrity — satisfiability checking, reachability, coverage enforcement, and narrative framework rules — that lightweight SDD tools do not provide. The claim is not "better than OpenSpec"; it is "the validation layer that makes SDD guarantees computable."

**The composition model (decided):** OpenSpec and Story Complete occupy adjacent layers. OpenSpec operates at the change-proposal layer (what to add or modify next). Story Complete operates at the validation layer (is the whole graph still satisfiable, covered, and coherent?). They compose; they do not compete.

**Content and feature decisions evaluated against this claim:**
- Does this feature make graph integrity guarantees more computable? → build it
- Does this feature duplicate what a delta-first SDD tool already does well? → validate instead of replace
- Does this content piece name the failure mode that graph integrity solves? → publish it

---

### 9. Marionette — The Spec-Driven Validation Triad

**The thesis:** The Story Complete universe is the single source of truth for what an implementation must do, how it must be structured, and how it must be experienced. Marionette is the name for the three conformance validators that check generated artifacts against that source of truth. AI harnesses generate; Marionette validates. The implementation is the marionette.

**Three arms. One graph.**

| Arm | Validates | Primary graph material |
|---|---|---|
| **Test Suite Validator** | Does the test suite cover what the spec declares? | `scene.expected_outcomes`, `pass_threshold`, `rules_in_effect`, `world_change[].sets`, `contrasts_with` |
| **Architecture Validator** | Does the service structure match the object graph? | `object.depends_on`, `object.outcomes`, `rule.assertion`, `follows_from` chains |
| **UI Design Validator** | Does the UI surface what the spec declares observable? | `object.exposes`, `character_state`, `location.spine_function`, `scene.expected_outcomes` |

#### Test Suite Validator

**What needs to be built:**
- [ ] `tools/test-suite-validator.py` — reads serialized universe graph; emits one test stub per scene; injects setup chain (from typed preconditions), assertions (from `## Expected Outcomes`), adversarial cases (from `## When It Goes Wrong`), NFR checks (from `rules_in_effect`), pass threshold
- [ ] `tools/eval-writer.py` — accepts test runner output; writes `eval_result.*` nodes back to the universe; fields: `scene_id`, `run_date`, `pass_rate`, `threshold`, `result`, `outcome_detail[]`
- [ ] Structured outcome format spec — parseable `## Expected Outcomes` format (outcome + severity + optional `assertion_expression`) that keeps prose human-readable while enabling Layer 3 determinism
- [ ] Regression fixture: `test.test-suite-validator-three-pigs` — golden output for the Three Little Pigs universe

#### Architecture Validator

**What needs to be built:**
- [ ] Architecture manifest format spec — structured description of services, dependencies, and event contracts; each service entry maps to an `object.*` node ID
- [ ] `tools/architecture-validator.py` — reads serialized universe graph + architecture manifest; checks service boundaries, dependency direction, event contracts, NFR satisfaction
- [ ] `module.architecture-conformance` — reasoning module for semantic scope checks
- [ ] `--slice architecture` enhancement on `serialize.py` — ensure architecture slice emits all fields needed by the validator

#### UI Design Validator

**What needs to be built:**
- [ ] UI design manifest format spec — structured description of what each screen exposes, how it navigates, and what error states it handles; each screen maps to a `scene.*` or `location.*` node ID
- [ ] `tools/ui-validator.py` — reads serialized universe graph + UI manifest; checks observability, navigation, error coverage, outcome completeness
- [ ] `module.ui-conformance` — reasoning module for emotional tone alignment and micro-copy appropriateness
- [ ] `--slice ui` enhancement on `serialize.py` — ensure UI slice emits all fields needed by the validator

---

### 10. Hosted Platform API and MCP Server `[active — Phase 4]`

**Architecture direction:** Story Complete is hosted. The platform exposes two interfaces: a REST API for programmatic access and an MCP server for AI agents. Both are authenticated by API key. Validation logic stays server-side.

**Design principle — prompt delegation:** Story Complete never calls an LLM. When a tool response requires LLM reasoning (Pass 4, contradiction resolution, INVEST/SPIDR narrative feedback), the MCP server returns a structured delegation prompt alongside the deterministic output. The calling agent executes that prompt locally using its own model and its own tokens. Story Complete supplies the guardrails; the agent supplies the intelligence.

**Two tiers, one server:**

| Tier | Auth | Capabilities | Cost model |
|---|---|---|---|
| **Local / Open Source** | None | Validate (Pass 1–3), serialize, export context — runs against local files | $0, self-hosted |
| **Hosted / API** | API key | Same + Pass 4 reasoning, Marionette reports, hosted universe storage | Free tier / Pro / per-call API |

**MCP tools inventory:**

| MCP Tool | Response type | CLI equivalent | Tier |
|---|---|---|---|
| `validate_universe` | Deterministic errors + optional delegation prompt | `nsm/validate.py` | Free / Hosted |
| `serialize_universe` | Deterministic graph JSON | `tools/serialize.py --slice <slice>` | Free / Hosted |
| `export_context` | Deterministic context package | `tools/nsm_context.py export` | Free / Hosted |
| `get_schema` | Schema content | `nsm/meta.schema.yaml` contents | Free |
| `marionette_test_suite` | Conformance report | `tools/test-suite-validator.py` | API key required |
| `marionette_architecture` | Conformance report | `tools/architecture-validator.py` | API key required |
| `marionette_ui` | Conformance report | `tools/ui-validator.py` | API key required |
| `scaffold_node` | Proposal → validate → write loop | `tools/scaffold.py` (Phase 5) | Free |
| `propose_edit` | Partial node update; merges patches, runs Pass 1+2, writes on pass | `tools/scaffold.py` (Phase 5) | Free |
| `resolve_contradiction` | Graph analysis + delegation prompt | (Phase 5) | Free |
| `review_story` | Graph analysis + delegation prompt (INVEST/SPIDR feedback) | (Phase 5) | Free |

**The tier gate is a single rule: any server-side token consumption is a paid feature.**

**What needs to be built (Phase 3 — local MCP server):** ✅ Complete

**What needs to be built (Phase 4 — hosted), in priority order:**

Completed: `Dockerfile`, inline universe content support, `fly.toml`, API key auth middleware (`Authorization: Bearer <key>` validated against Supabase `api_keys`; 60 s in-process cache; active only when `SUPABASE_URL` is set).

**Before the deploy workflow can be built:** two external services must be provisioned first.

- [ ] **Supabase** — unpause project; run `api_keys` + `usage_events` schema SQL; enable RLS; collect Project URL and service_role key
- [ ] **Fly.io** — create account; install `flyctl`; `fly apps create story-complete`; `fly secrets set SUPABASE_URL=... SUPABASE_SERVICE_ROLE_KEY=...`; generate deploy token (`fly tokens create deploy -x 999999h`) and save as GitHub secret `FLY_API_TOKEN`

1. - [ ] GitHub Actions deploy workflow — triggered on push to `main`; gates on `python nsm/validate.py --test`; builds image and deploys to Fly.io; requires `FLY_API_TOKEN` GitHub secret
4. - [ ] **Story Complete GitHub Action** (reusable) — the distribution channel; authors add one workflow file to their universe repo, store their API key as a GitHub secret; the action reads all `.md` files, sends them as `universe_content` to the hosted MCP server, and reports pass/fail as a CI check; validation logic never runs locally; this is the product's primary adoption surface
   - **Distribution:** the action must live in a dedicated public GitHub repository (e.g. `marc-gardiner/story-complete-action`) with its own `action.yml`; once published, submit to the GitHub Marketplace for discoverability; authors reference it as `uses: marc-gardiner/story-complete-action@v1` in their workflow files
5. - [ ] Marionette tools behind key auth middleware
6. - [ ] Usage metering: calls per key per month, emitted to Supabase `usage_events` for billing tier enforcement

**Supabase schema:**

```sql
-- Users managed by Supabase Auth (built-in)

create table api_keys (
  id           uuid primary key default gen_random_uuid(),
  user_id      uuid references auth.users not null,
  key_hash     text not null unique,       -- SHA-256 of the issued key; never store plaintext
  name         text,                       -- user-assigned label (e.g. "CI pipeline")
  tier         text not null default 'free' check (tier in ('free', 'pro', 'api')),
  quota        integer not null default 1000, -- calls per month
  created_at   timestamptz not null default now(),
  last_used_at timestamptz,
  expires_at   timestamptz
);

create table usage_events (
  id           uuid primary key default gen_random_uuid(),
  key_id       uuid references api_keys not null,
  tool_name    text not null,             -- e.g. validate_universe, marionette_test_suite
  universe_id  text,                      -- user-supplied identifier; not a FK
  called_at    timestamptz not null default now(),
  server_side_tokens integer default 0   -- non-zero only for paid Pass 4 / Marionette calls
);

create index on usage_events (key_id, called_at);
```

Row-level security: users may only read their own `api_keys` and `usage_events` rows. Key hashes are written server-side only; the plaintext key is shown once at issuance and never stored.

**Universe ownership model:**

| Model | How it works | Phase |
|---|---|---|
| **Stateless** | Agent/Action sends all universe files as `universe_content` per call; nothing stored server-side | Phase 4 |
| **Stateful + incremental** | Universe stored server-side (keyed by commit SHA); diff computed against baseline; only changed nodes re-evaluated for Pass 1; Pass 2–3 always runs on full graph | Phase 5+ |

**On incremental validation:** Pass 1 (schema conformance) is per-node and could run on changed files only. Pass 2 (reference resolution) and Pass 3 (satisfiability, reachability, coverage) are whole-graph operations — you cannot check whether a precondition is satisfiable without the full scene graph. True incremental validation for Pass 2+ requires a stored baseline graph to diff against, which is the Phase 5 stateful model. In Phase 4, the full universe is sent per call. For the largest current universe (Curse of Strahd, ~100 nodes at ~3KB each), the payload is ~300KB — trivially small for an HTTP call. Incremental is a Phase 5 optimization, not a Phase 4 blocker.

---

### 11. Universe Management Portal `[planned — Phase 4]`

A web dashboard for managing the hosted validation service. Not an authoring tool — users continue to write nodes in their existing tools. The portal is the administrative surface for everything the MCP server produces.

**What it covers:**
- API key issuance and management (create, label, revoke, view last-used)
- Usage dashboard: calls per tool per month, quota remaining, tier status
- Validation history: past `validate_universe` runs with pass/fail and issue lists
- Marionette report browser: stored conformance reports per universe, per run
- Universe registry: named universe identifiers for MCP calls (stateful model, Phase 5+)

**Technology:** Supabase auth + data; lightweight frontend (Next.js or plain HTML + Supabase JS client). No custom backend — the portal talks directly to Supabase via the client SDK; key issuance and usage writes go through Supabase RLS and server-side functions.

**What needs to be built:**
- [ ] Auth flow: Supabase email/password + magic link
- [ ] API key management UI: issue key (name + tier), copy plaintext once, list active keys, revoke
- [ ] Usage dashboard: calls this month vs quota, per-tool breakdown, last-used timestamps
- [ ] Validation history table: universe id, timestamp, overall result, issue count — links to full report
- [ ] Hosted deployment: Vercel (static); Supabase project URL and anon key via environment variables

---

### 12. Product Pass — ROI Analysis `[decide before Goal #10]`

Lenny's Product Pass ($200/year Annual; $400/year Insider) bundles tools that map to specific Story Complete capability milestones. The decision rule is: **introduce a tool only when the capability it enables is on the critical path.** Complexity introduced before its milestone costs more in maintenance and cognitive overhead than the tool saves.

---

#### Maturity Milestones

| Milestone | Criteria | Phase |
|---|---|---|
| **M1** | Infrastructure live: Supabase + hosting operational; first API key issuable | Phase 4 |
| **M2** | First hosted E2E: real universe validated against the hosted MCP server end-to-end | Phase 4 |
| **M3** | Distribution: GitHub Action live; first external user validates via CI; public repo + landing page live | Phase 4 |
| **M4** | Portal live: self-service signup operational; API key management + usage dashboard | Phase 4 |
| **M5** | Marionette: at least one arm (Test Suite Validator) in production behind paid tier | Phase 5 |
| **M6** | Execution connectors: Jira sync, Gherkin export live | Phase 6 |

---

#### Annual Tier ($200/year)

**ROI verdict: subscribe before M1.**
Supabase ($300 value) is a critical-path infrastructure item. The Annual subscription is ROI-positive before a single line of Phase 4 code ships. No other justification is required for the Annual tier — the Supabase offset alone closes it.

| Tool | Introduce at | Rationale |
|---|---|---|
| **Supabase** | Before M1 | Critical-path item; $300 value; the primary reason to subscribe Annual before provisioning |
| **Cursor** | M0 (now) | NSM node authoring, schema autocomplete — marginal if already on a comparable IDE |
| **Warp** | M0 (now) | Terminal for `validate.py` — marginal if existing terminal is adequate; no switching cost either way |
| **Linear** | M1 | Issue tracking for Phase 4 coordination; activate alongside infrastructure provisioning |
| **Google AI Pro** | M2 | Pass 4 reasoning assistance; not needed before LLM authoring layer is exercised |
| **Granola** | M2 | Stakeholder meetings → scene frontmatter; value tied to external onboarding volume |
| **Notion** | M2 | Collaborative authoring; only relevant once the team grows beyond solo |
| **ChatPRD** | M3 | Converting external PRDs to Story Complete nodes; activate at the distribution moment, not before |
| **Perplexity** | M3 | Competitive positioning research for launch; not needed before public presence is live |
| **Gamma** | M3 | Marionette report → stakeholder deck; distribution artifact — not needed before M3 |
| **Gumloop** | M5 | Batch Pass 4 fan-out and coverage aggregation; premature before Marionette load exists |
| **Fin/Intercom** | M4+ | Customer support tooling; irrelevant before Portal live and first paid users |
| **n8n** | M5 | Automation workflows; not needed before execution connector scale |

---

#### Insider Tier ($400/year, +$200 over Annual)

**ROI verdict: defer to M3.**
No Insider-exclusive tool is on the critical path before M3. Fly.io is already the configured deployment target — Railway is redundant until contract renewal or a cost trigger. Lovable and Magic Patterns are premature before the Portal spec is locked. The $200 delta is recovered at M3 when Framer (marketing site) + Canva (launch visuals) come onto the critical path together.

| Tool | Introduce at | Rationale |
|---|---|---|
| **Amp** | M1+ (ongoing) | Agentic write-validate-fix loop for Story Complete itself; low overhead; can activate at M1 |
| **Framer** | M3 | Marketing site required before external users; first Insider-exclusive on the critical path |
| **Canva Business** | M3 | Visual assets for launch (graph diagrams, node type cards); pairs with Framer at the same milestone |
| **Manus** | M3–M4 | Autonomous universe bootstrapping; value tied to external onboarding volume — not before |
| **Lovable** | M4 | Portal / web authoring surface acceleration; premature before Portal spec is locked at M3 milestone review |
| **Magic Patterns** | M4 | UI component library; only needed once Lovable authoring surface is in active build |
| **Mobbin** | M4 | UI design reference for authoring surface; same milestone as Lovable |
| **ElevenLabs** | M5 | Narrated Marionette report briefs; clearly Phase 5 — value does not exist before Marionette ships |
| **Railway** | Evaluate at M4 | Fly.io is already configured; do not switch for its own sake — evaluate only if Fly.io monthly cost exceeds ~$15 or at natural contract renewal |
| **Factory** | M6 | Execution connector code generation from NSM spec; Phase 6 only |

---

#### Open Decisions

- [ ] Subscribe to Annual tier before provisioning Supabase — or defer if provisioning is not imminent
- [ ] Confirm Insider tier entry point: M3 (Framer + Canva on critical path for launch) or M4 (if landing page is deferred or built another way)
- [ ] Set a Fly.io cost checkpoint at M2 (first live traffic): if monthly cost consistently exceeds ~$15, re-evaluate Railway at the M4 milestone review — not before
- [ ] Confirm Lovable vs plain HTML/Next.js for the Portal at M3 milestone review, not before Portal spec is locked

---

### 13. Internal Drift Management Strategy `[deferred — pre-user launch gate]`

The taxonomy incident (Goal 5) is a proof case: a schema change in one file left three other files inconsistent for weeks with no automated detection. The four authoritative layers of the framework are:

1. **Schema** — `nsm/meta.*.yaml` (the contract)
2. **Validator code** — `nsm/_pass3_*.py` (the enforcement)
3. **Documentation** — `docs/` (the communication)
4. **Reference universes** — `universes/career-compass/`, `universes/three-pigs/` (the proof)

These four layers must be in sync at all times. Today there is no mechanism to detect or prevent drift between them. This is acceptable while there is one author and zero external users. It is not acceptable once users exist — silent failures and misleading validator output are trust-destroying.

**What needs to be designed and built:**

- [ ] **Drift detection tests** — Pass 4 fixtures (or a pre-PR script) that cross-check `meta.invest-gate.yaml` and `meta.spidr-gate.yaml` conditions against what `_pass3_invest.py` and `_pass3_spidr.py` actually check; any divergence is a test failure, not a warning
- [ ] **Schema change checklist in `docs/CONTRIBUTING.md`** — every file that must be reviewed on any schema field addition, taxonomy change, or validator pass addition; the checklist is checked off in the PR description before merge
- [ ] **Reference universe coverage contract** — formal declaration (as a Pass 4 fixture) that career-compass and three-pigs must exercise every INVEST and SPIDR check, both pass and fail paths; gaps in coverage are fixture failures
- [ ] **Changelog cross-referencing convention** — schema changelog entries in `meta.schema.yaml` must name the validator files, meta-gate files, and doc sections they affect; PR template requires the author to confirm each named file was reviewed

**The invariant:** Documentation drives the schema. The schema drives the validator. The validator drives the reference universes. Any PR that touches one layer without updating the downstream layers is rejected at CI. This is enforced structurally, not by convention.

**Permanent `/health-check` protocol addition:** Every health check run must include a drift audit covering: (1) do `meta.invest-gate.yaml` and `meta.spidr-gate.yaml` conditions match what `_pass3_invest.py` and `_pass3_spidr.py` actually check? (2) does every INVEST/SPIDR check have a reference universe fixture exercising its pass and fail paths? (3) does `docs/AUTHORING.md` describe every field currently in `meta.schema.yaml`? Any gap is a HIGH finding, not a MEDIUM. The taxonomy drift from May 2026 would have been caught in one health-check cycle under this protocol.

---

## Phase 3 — Validation Pipeline ✅ Complete

Pass 1 (structural), Pass 2 (reference resolution), Pass 3 (semantic graph: satisfiability, reachability, world change closure, circular `follows_from`, coverage, INVEST, SPIDR, cross-story coherence, arc health, decision_log, milestone coherence, QUS conflict detection), Pass 4 (universe fixture assertions), genre-aware pass execution, variable resolver, instrumentation registry validation, Python tooling unit tests, GitHub Actions CI — all complete at schema v1.6.

`tools/serialize.py` and `tools/nsm_context.py` complete. `tools/mcp_server.py` (local MCP server) complete.

---

## Architectural Diagramming

`tools/visualize.py` produces a self-contained interactive HTML file from the serialized universe graph. This is the primary visualization surface — no Mermaid replacement needed.

### Architecture Docs

Authored Mermaid diagrams in `docs/` describing Story Complete's own pipeline and structure — not generated, maintained as first-class documentation.

- [ ] Validator pipeline diagram: Pass 1 → Pass 2 → Pass 3 → Pass 4 flow with failure signals at each boundary
- [ ] Tooling pipeline diagram: `validate.py` → `serialize.py` → `nsm_context.py` → consumer data flow
- [ ] Node type relationship diagram: all node types, required fields, and permitted connection types

---

## Production Infrastructure

**Current:** Schema in GitHub + local MCP server. Zero hosted infrastructure required during development.

**CI/CD — complete:** GitHub Actions workflow, `--format json` flag, `pip-audit`, PostToolUse hook, `status: draft` suppression, story-scoped authoring protocol in `CLAUDE.md`.

**CI/CD — remaining:**
- [ ] GitLab CI template: equivalent workflow for GitLab-hosted universes

**Public presence:**
- [ ] GitHub repository (public): permanent URL; working validator; forkable — publish after Piece 2 article
- [ ] Domain and landing page: minimum viable landing page before Phase 4 hosted launch

**Hosted infrastructure (Phase 4):**

| Tier | Service | Cost | When |
|---|---|---|---|
| Phase 4 start | Supabase free | $0 | API keys + usage only |
| Phase 5 | Supabase Starter | $25/month | Growing teams |
| Phase 5+ | Supabase Pro + serverless backend | $125+/month | Enterprise |

---

## Ecosystem Integrations

Story Complete produces the validated graph. Ecosystem integrations are the surfaces through which that graph connects to adjacent tooling.

### Implementation Project Templates

- [x] `templates/CLAUDE.md` — Claude Code context file for implementation projects; instructs Claude on graph literacy, node type semantics, connection meanings, task patterns, invariants, and the upstream reporting protocol
- [x] `docs/SETUP.md` — "Starting an Implementation Project" section documenting the `story-spec/` convention
- [ ] `tools/init-impl-project.py` — scaffolding script: accepts `--universe <name>` and `--output <dir>`; runs `nsm-context export`, copies `templates/CLAUDE.md`, creates `story-spec/`

---

### OpenSpec `[priority]`

- [ ] `--slice openspec` flag: emit per-capability `spec.md` files in OpenSpec SHALL-statement format derived from `scene.expected_outcomes[]`
- [ ] OpenSpec import utility: parse OpenSpec `spec.md` SHALL-statement files and scaffold `object.` nodes; output is draft nodes for author review, not auto-merged
- [ ] Story Complete + OpenSpec composition guide: "OpenSpec tells your AI what to change next; Story Complete tells your AI the full validated state of what exists."

### Gherkin Bridge

- [ ] Gherkin import utility: parse `.feature` files and scaffold scene nodes from Given/When/Then; output is draft scenes for author review
- [ ] Story Complete vs. BDD comparison guide: target: teams that tried Cucumber and found it brittle

### Graph Delta Analysis (`--diff` mode) `[priority]`

*Directly addresses the brownfield change-communication gap; closes Story Complete's clearest disadvantage relative to delta-first SDD tools.*

- [ ] Reachability regressions: stories reachable before the change and not after
- [ ] New contradictions introduced: `contradicts` edges that did not exist in the prior state
- [ ] Downstream confidence impact: scenes whose precondition chains pass through a modified scene
- [ ] Coverage regressions: objects or characters that had scene coverage before and do not after

---

## Roadmap Phases

### Phase 0 — Foundation ✅ Complete

Schema v1.0: node type schema, connection type taxonomy, JSON front matter format, variable interpolation syntax, folder structure as ontology. Reference implementation: Career Compass.

### Phase 0.5 — Schema v1.1 and Three Pigs POC ✅ Complete

Multi-character support, `condition.` and `eval_result.` node types, `status: stub`, `tags`, `prominence`. Three Little Pigs universe. Deterministic regression test corpus.

### Phase 1 — Story Taxonomy and Readiness Framework ✅ Complete

INVEST and SPIDR quality gates. Schema v1.2–v1.3: `world_change[]`, `object.outcomes`, `milestone`, `scene_type`, `story_type`, `universe.` node type, genre profiles, `story.decision_log`, `story.success_criteria`, `scene.expected_outcomes[].telemetry`, `scene.character_state`, `story.emotional_arc`.

### Phase 3 — Validation Pipeline ✅ Complete

See Phase 3 summary above.

### Phase 4 — Hosted Validation Service `[active]`

Hosted MCP server, API key issuance, Supabase auth + billing, GitHub Actions deploy pipeline. See Goal #10 for full checklist.

### Phase 5 — Marionette `[planned]`

Test Suite Validator, Architecture Validator, UI Design Validator. Stateful hosted universe model. See Goal #9 for full checklist.

### Phase 6 — Execution Connectors `[planned]`

Jira story/scene/outcome sync, Gherkin export, bidirectional status. See [VISION.md](VISION.md) for full spec.
