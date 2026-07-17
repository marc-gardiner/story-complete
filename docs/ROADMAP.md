# Story Complete — Roadmap

Active work and phase checklists. For closed principles and foundational decisions, see [PRINCIPLES.md](PRINCIPLES.md). For long-term strategy and domain expansion, see [VISION.md](VISION.md).

---

## Product Direction

Story Complete is a **validation service**. It does not provide an authoring tool — users already have one (Claude, Cursor, VS Code, plain markdown). The lowest-friction offer is an MCP server that validates what they are already authoring, in the tool they are already using, without requiring any behaviour change.

**The architecture:**
- Schema is open source — tells users what to author; the adoption channel
- Validator passes are server-side — the business logic; the moat
- MCP server is the only external interface — local (free) for development, hosted (paid) for teams and CI

**Deployment track (added 2026-07-10):** the near-term deployment context is an internal product & software engineering team (authoring surfaces: Claude Code and Claude Cowork), not a public SaaS launch. Validation runs at three tiers: **local** (PostToolUse hook + pre-commit hook + `validate.py --path` — nothing transmitted), **PR gate** (GitHub Action running the engine in-runner — no hosted dependency), and a **remote connector** for Cowork only (the sole tier that transmits universe content; may be eliminated if the Cowork sandbox runs the validator directly). The server-side moat architecture above is retained as the long-term SaaS direction but does not govern near-term sequencing. Whole-graph evaluation (Pass 2–3) is intrinsic; whole-graph *transmission* is an artifact of the SaaS topology only.

**Retired:**
- Obsidian Plugin — users have authoring tools; building another one is the wrong bet
- Web CMS — same reason
- Community Plugin — same reason
- Pre-commit hook — *SaaS track only* (ships validator logic to the user's machine; conflicts with the server-side moat). Reinstated on the internal track, where the moat constraint does not apply — see Goal #15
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

*Resequenced 2026-07-10 for the internal-team deployment track. Decision dependencies — top to bottom.*

| Priority | Item | Type | Dependency |
|---|---|---|---|
| ~~1~~ | ~~Authoring instructions: spec-repo kit + generated authoring guide (Goal #15)~~ | — | ✅ Complete 2026-07-11 |
| ~~2~~ | ~~Engine packaging + hook templates (Goal #15)~~ | — | ✅ Complete 2026-07-11 — engine installs from a pinned tag; `nsm-validate` / `nsm-context` / `nsm-serialize` |
| ~~3~~ | ~~GitHub Action merge gate — in-runner (Goal #10, internal variant)~~ | — | ✅ Complete 2026-07-11 — `action.yml` composite action; wheel published per release; branch protection makes the check required |
| ~~4~~ | ~~Drift-detection minimum (Goal #13, first item)~~ | — | ✅ Complete 2026-07-11 — gate specs and gate code share one rule identity; divergence fails CI (BR-G11) |
| **5** | Ratification — Story Complete as the single signer (Goal #15) | **Build** | **Next.** The pilot is signing now — 11 nodes at 2026-07-16, ~240 to go — under a hash the engine does not own. Every node signed before this ships is a node re-signed after, or a byte-for-byte compatibility burden forever. Defines the one fingerprint that #7 (BR-M6 staleness) then consumes for free |
| **6** | Pilot universe + team onboarding (Goal #15) | **Author** | Build side unblocked. **Gated on the prior-inventions exclusion** (Goal #15 governance prerequisite) — the license now permits company use; the IP-ownership question does not |
| **7** | Marionette Test Suite Validator + closed-loop regeneration (Goals #9 + #14) | **Build** | The enforcement mechanism — resequenced up from Phase 5 per Goal #14; needs #6 for a live target. Inherits the fingerprint from #5 rather than defining a second one |
| **8** | Cowork connector (Goal #10): hosted MCP vs sandbox-local | **Decide → Build** | The only tier that transmits universe content; Supabase + Fly.io provisioning are conditional on this decision |

*Removed from the stack (2026-07-10):* Product Pass ROI gate (Goal #12 — dissolved under company procurement), Universe Management Portal (Goal #11 — deferred; a key-issuance script suffices for one team), public presence (deferred — no external users on this track).

---

## Repository Health

*Constant priority — reviewed on every PR cycle, not deferred to a scheduled pass.*

**This quarter:**
- [ ] `universes/curse-of-strahd` — promote the 5 stub objects (`object.barovia-roads`, `object.castle-domain`, `object.castle-entrance`, `object.refuge-sought`, `object.village-settlement`) when design is ready
- [ ] `templates/spec-repo/pre-commit` uses `realpath --relative-to`, which is GNU coreutils. Works in Git Bash and on Linux CI; a colleague on macOS with BSD `realpath` would hit it. Not a problem for a solo Windows author; it is one at the pilot
- [ ] `universes/career-compass` — four stories now warn on `propp.acquisition-outcome-required`: `story.applying-to-a-match`, `story.career-path-exploration`, `story.skills-gap-exploration`, `story.return-visit-job-search`. Each is a `core-journey` that produces no `outcome_type: signal` outcome — it delivers nothing the character can act on. The finding was always true and was unreachable until v0.3.0, because the stories carried unregistered `story_type` values (`transactional`, `exploratory`, `return-visit`) and `_pass3_propp` silently skips a type it cannot resolve. Two candidate resolutions, and the choice is the authoring decision: author the missing signal outcomes, or conclude these are not core journeys and that the taxonomy needs a type for a secondary value path (the remap to `core-journey` was the closest honest fit among registered types, not a comfortable one)

**Deferred:**
- Arc node type (`arc.` prefix, `arcs/` folder) is in the schema and naming convention table but unused — deferred to Phase 5; natural introduction point is Marionette arc-level conformance checking
- `tools/serialize.py` — at ~375 lines; no further split needed until next extension

---

## Near-Term Goals

*Goals are numbered as stable identifiers, not priority ranks. Current sequencing is in the Active Priority Stack above. Goals 9, 13, 14, and 15 carry the immediate internal-track work; Goal 10 is conditional on the Cowork connector decision; all others are subsequent.*

### 0. Repository & Codebase Health

*Source: project health check run 2026-05-28. All 13 findings resolved 2026-05-28.*

All items from the 2026-05-28 health check are closed. Next health check due before Phase 4 launch (see Goal #13 — Internal Drift Management Strategy).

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

Model Chronium as a complete Story Complete universe. **Correction (2026-07-06):** the canonical universe no longer lives in this repo's `.untracked/` — it was built out directly in the Chronium product repo at `chronium/universe/chronium/` (77 scenes, 67 objects, 24 stories, 6 characters, 13 locations, 17 rules, 11 conditions, 4 arcs) and is actively maintained there as the primary context input for Chronium's own port-session harness. The `.untracked/chronium/` copy in this repo is a stale pre-rebrand draft (park/lottery-era vocabulary, superseded by Chronium's own de-verticalization work) — archived, not canonical.

**Why this matters:** First private, large-scale product-spec universe. Validates that Story Complete scales from POC to production scale, and exercises `--path` on both `validate.py` and `visualize.py` against externally-hosted universe material — proven working 2026-07-06 (`validate.py --path <chronium-repo>/universe/chronium`: Pass 1 FAIL on 4 unregistered `genre`/`scene_type` values, Pass 3 FAIL on 19 structural findings, Pass 2/4 clean once Pass 1 is fixed; remediation tracked in the Chronium repo's own `ROADMAP.md` § Phase 3 Universe reconciliation).

- Phase 3 — Full Scene Coverage (planned)

---

### 5. Scene Type Coverage Role ✅ Complete (2026-07-10)

Shipped as schema v1.10: `coverage_role` optional scene field; INVEST V/T (BR-IV2/BR-IV6) and object adversarial coverage (BR-I6) read it first, with the legacy compound-`scene_type` convention honoured as a deprecated fallback; BR-S16 Pass 1 enum check; `happy_path_required` genre override key; career-compass migrated (verified behavior-neutral); docs contradictions resolved. See [CHANGELOG.md](CHANGELOG.md).

---

### 6. Governance Definition of Done

> **A new contributor can follow any precondition chain, identify its satisfying world_change, and understand the character's state at each scene without asking a human.**

This is testable. After any new universe is published, select a scene a first-time reader might arrive at without prior context. Verify that all referenced nodes, character states, and precondition sources are resolvable within two connection hops using only the node files.

---

### 7. Narrative Integrity Framework ✅ Complete

Four deterministic structural checks derived from narrative theory frameworks (Greimas, Propp, Dramatica, Genette), applied as Pass 3 rules. Schema additions (A1–A4), integrity rules (B1–B7), node backfill (C1–C5), and test fixtures (D1–D7) all shipped in Phase 3. See [CHANGELOG.md](CHANGELOG.md) for details.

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

**Resequenced (2026-07-10):** the Test Suite Validator arm is promoted to the Active Priority Stack (Priority 7) as the enforcement mechanism, per Goal #14's argument that conformance checking is existential rather than a paid-tier feature. It ships with closed-loop regeneration (violation → precise next instruction). The Architecture and UI arms remain Phase 5.

**The thesis:** The Story Complete universe is the single source of truth for what an implementation must do, how it must be structured, and how it must be experienced. Marionette is the name for the three conformance validators that check generated artifacts against that source of truth. AI harnesses generate; Marionette validates. The implementation is the marionette.

**Three arms. One graph.**

| Arm | Validates | Primary graph material |
|---|---|---|
| **Test Suite Validator** | Does the test suite cover what the spec declares? | `scene.expected_outcomes`, `pass_threshold`, `rules_in_effect`, `world_change[].sets`, `contrasts_with` |
| **Architecture Validator** | Does the service structure match the object graph? | `object.depends_on`, `object.outcomes`, `rule.assertion`, `follows_from` chains |
| **UI Design Validator** | Does the UI surface what the spec declares observable? | `object.exposes`, `character_state`, `location.spine_function`, `scene.expected_outcomes` |

**The layer taxonomy (all arms).** Each arm runs the five-layer sequence defined in
`docs/ARCHITECTURE.md` § The Marionette layer taxonomy: Layer 0 (deterministic manifest
extraction — observed behaviour, never a self-report), Layers 1–3 (manifest conformance,
reference resolution, assertion matching — deterministic, blocking), Layer 4 (semantic
adequacy — delegated LLM, warn-only). The determinism boundary sits between Layer 3 and
Layer 4 and mirrors the validator's own Pass 1–3 / Pass 4 split. Rules catalogued as
BR-M1…BR-M7 (`docs/BUSINESS-RULES.md` Category 11, all GAP until fixtures exist).
Self-model spec: `object.test-suite-validator`, `story.marionette-conformance`.

#### Test Suite Validator

**Critical-path dependency — build this first:**
- [ ] **Structured outcome format spec** — every `## Expected Outcomes` entry carries a stable outcome ID (`scene.{id}/o{n}`), severity, and optional `assertion_expression`; generated tests carry the ID they cover. Without stable IDs, test↔outcome matching is inherently semantic and Layer 3 collapses into Layer 4 — the conformance check degrades from set arithmetic to an LLM opinion. This is not one bullet among several; it is the dependency the entire enforcement claim rests on. Additive schema change; follows the schema-change checklist. (BR-M3 prerequisite)

**What needs to be built:**
- [ ] Layer 0 extraction spec — the test manifest is derived from the implementation artifact by deterministic test collection (e.g. runner-native discovery), carrying an extraction provenance record; a manifest without provenance is rejected (BR-M1). Extraction runs client-side — Story Complete never sees the consumer's code
- [ ] `tools/test-suite-validator.py` — reads serialized universe graph; emits one test stub per scene; injects setup chain (from typed preconditions), assertions (from `## Expected Outcomes`, by stable outcome ID), adversarial cases (from `## When It Goes Wrong`), NFR checks (from `rules_in_effect`), pass threshold (BR-M2…BR-M5)
- [ ] `tools/eval-writer.py` — accepts test runner output; writes `eval_result.*` nodes back to the universe; fields: `scene_id`, `run_date`, `pass_rate`, `threshold`, `result`, `outcome_detail[]`, plus a **content hash of the scene's outcome block at run time** — the staleness anchor (BR-M6)
- [ ] Staleness check — a scene whose latest `eval_result` hash mismatches its current outcome block is reported *conformance unknown*, never passing (BR-M6)
- [ ] Closed-loop violation contract — every Layer 0–3 violation is a machine-readable object (rule id, scene id, outcome id, expected/actual) rendered into the next instruction by a deterministic template; instruction text is never LLM-generated
- [ ] Severity policy enforcement — the report generator refuses to emit a Layer 4 finding at blocking severity (BR-M7)
- [ ] Regression fixtures: `test.test-suite-validator-three-pigs` (golden output for the Three Little Pigs universe) + the `test.marionette-*` fixtures that promote BR-M1…BR-M7 from GAP to ACTIVE
- [ ] `pass_threshold` semantics clarification — for deterministically evaluated scenes the threshold must be 1.0 (sub-1.0 legitimizes flakiness); sub-1.0 thresholds are meaningful only for stochastic/LLM-backed features. Schema description change (protected file; follows the schema-change checklist)

#### Architecture Validator

**What needs to be built:**
- [ ] Architecture manifest format spec — structured description of services, dependencies, and event contracts; each service entry maps to an `object.*` node ID
- [ ] Layer 0 extraction spec — the manifest is derived from the implementation by deterministic static analysis (import graph, service registry, event contract definitions), not accepted as an AI-generated self-description; a manifest that conforms to the spec proves nothing about the code unless it is mechanically derived from the code (BR-M1)
- [ ] `tools/architecture-validator.py` — reads serialized universe graph + extracted architecture manifest; checks service boundaries, dependency direction, event contracts, NFR satisfaction
- [ ] `module.architecture-conformance` — reasoning module for semantic scope checks (Layer 4, warn-only)
- [ ] `--slice architecture` enhancement on `serialize.py` — ensure architecture slice emits all fields needed by the validator

#### UI Design Validator

**What needs to be built:**
- [ ] UI design manifest format spec — structured description of what each screen exposes, how it navigates, and what error states it handles; each screen maps to a `scene.*` or `location.*` node ID
- [ ] Layer 0 extraction spec — the manifest is derived from the implementation by deterministic extraction (route table, component tree, error boundary registry) where the UI stack permits; where it does not, the manifest is flagged as described-not-observed and the report says so (BR-M1, degraded mode)
- [ ] `tools/ui-validator.py` — reads serialized universe graph + extracted UI manifest; checks observability, navigation, error coverage, outcome completeness
- [ ] `module.ui-conformance` — reasoning module for emotional tone alignment and micro-copy appropriateness (Layer 4, warn-only — this arm is the most Layer 4-heavy by nature, which is precisely why its semantic findings must never block)
- [ ] `--slice ui` enhancement on `serialize.py` — ensure UI slice emits all fields needed by the validator

---

### 10. Hosted Platform API and MCP Server `[conditional — Phase 4]`

**Internal-track variant (2026-07-10):** CI validation runs **in-runner** via the GitHub Action — the Action checks out the spec repo, installs the engine at a pinned tag, and runs `validate.py --path` with no API key and no network dependency. The hosted MCP endpoint is required only as the Claude Cowork connector, and only if the sandbox-local option (Cowork clones the spec repo and runs the validator directly) is rejected after prototyping. The Supabase and Fly.io provisioning items below are **conditional on that decision**. The hosted-Action distribution model described below remains the SaaS-track design, unchanged.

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

### 11. Universe Management Portal `[deferred — internal track needs only a key-issuance script]`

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

### 12. Product Pass — ROI Analysis `[dissolved 2026-07-10 — company procurement replaces the personal-subscription calculus; retained for reference]`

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

### 13. Internal Drift Management Strategy `[first item promoted to Priority 5 — 2026-07-10; remainder pre-scale gate]`

The taxonomy incident (Goal 5) is a proof case: a schema change in one file left three other files inconsistent for weeks with no automated detection. The four authoritative layers of the framework are:

1. **Schema** — `nsm/meta.*.yaml` (the contract)
2. **Validator code** — `nsm/_pass3_*.py` (the enforcement)
3. **Documentation** — `docs/` (the communication)
4. **Reference universes** — `universes/career-compass/`, `universes/three-pigs/` (the proof)

These four layers must be in sync at all times. Today there is no mechanism to detect or prevent drift between them. This is acceptable while there is one author and zero external users. It is not acceptable once users exist — silent failures and misleading validator output are trust-destroying.

**What needs to be designed and built:**

**Drift detection tests** ✅ Complete (2026-07-11) — the gate specs and the gate code now share one rule identity (`rule_id` on every `Issue`; severity read from the meta file, not restated in Python). `tests/test_gate_drift.py` fails on any of four divergences: a rule declared but not implemented, implemented but not declared, declared but exercised by no fixture, or a spec whose prose block contradicts its own `pass_3_rules` list. See [CHANGELOG.md](CHANGELOG.md).

- [ ] **Schema change checklist in `docs/CONTRIBUTING.md`** — every file that must be reviewed on any schema field addition, taxonomy change, or validator pass addition; the checklist is checked off in the PR description before merge
- [ ] **Reference universe coverage contract** — formal declaration (as a Pass 4 fixture) that career-compass and three-pigs must exercise every INVEST and SPIDR check, both pass and fail paths; gaps in coverage are fixture failures
- [ ] **Changelog cross-referencing convention** — schema changelog entries in `meta.schema.yaml` must name the validator files, meta-gate files, and doc sections they affect; PR template requires the author to confirm each named file was reviewed

**The invariant:** Documentation drives the schema. The schema drives the validator. The validator drives the reference universes. Any PR that touches one layer without updating the downstream layers is rejected at CI. This is enforced structurally, not by convention.

**Permanent `/health-check` protocol addition:** Every health check run must include a drift audit covering: (1) do `meta.invest-gate.yaml` and `meta.spidr-gate.yaml` conditions match what `_pass3_invest.py` and `_pass3_spidr.py` actually check? (2) does every INVEST/SPIDR check have a reference universe fixture exercising its pass and fail paths? (3) does `docs/AUTHORING.md` describe every field currently in `meta.schema.yaml`? Any gap is a HIGH finding, not a MEDIUM. The taxonomy drift from May 2026 would have been caught in one health-check cycle under this protocol.

---

### 14. Spine Enforcement at Generation Time — Closing the Knowledge-Conflict Gap `[from SDD landscape research, 2026-06]`

Source: `docs/research/spec-harness-state-of-the-art.md` — an external survey of the spec-driven-development field (GitHub Spec Kit, AWS Kiro, Tessl, OpenSpec, BMAD, Google Antigravity, formal methods). Verdict: Story Complete's typed-graph approach is genuinely differentiated — no competitor models world-state or preconditions as first-class objects, or implements spec↔code conformance testing — but the core bet is not yet *cashed*. `CLAUDE.md § The Enforcement Principle` codifies the reframe this research produced: stop trying to get the model to *respect* the spine via prompting; make every override a deterministic, catchable graph violation instead.

The memo's priority-ordered gap list (§5.4), reconciled against what's already designed elsewhere so nothing here duplicates existing work:

- [ ] **Prioritize Marionette (Goal #9) as the enforcement mechanism, not just a paid-tier feature.** A conformance check that runs after generation and fails loudly is "the antidote to stubbornness" — the deterministic catch is what makes the spine non-overridable. **Resequenced 2026-07-10:** the Test Suite Validator arm is now Priority 7 in the Active Priority Stack.
- [ ] **Design closed-loop regeneration** — when a Marionette/validator check fails, feed the *specific* violation back as the next instruction (e.g. "`scene.X` precondition `Y` is no longer satisfiable; revise") rather than a generic "follow the spec." **Scheduled 2026-07-10:** ships alongside the Test Suite Validator at Priority 7 (an `--format agent` rendering of the already-structured violation list).
- [ ] **Build stability detection** — already designed in `docs/VISION.md` (Pass 4 audit logging: diff a node's Pass 4 output across two consecutive runs on an unchanged file; significant divergence flags an underspecified prompt or genuinely ambiguous prose). Designed, not built or scheduled.
- [ ] **Push schema-constrained generation as far up the authoring loop as possible** — already part of the Scaffolding tool design (`docs/VISION.md`: JSON-constrained generation for node authoring). Not yet scheduled as a standalone milestone.

**Not yet decided:** whether this becomes its own phase or folds into Goal #9 / Phase 5 — flagged here so the four items aren't lost track of, not to force a sequencing decision today. *(Partially resolved 2026-07-10: items 1–2 are scheduled at Priority 7 of the Active Priority Stack; items 3–4 remain unscheduled.)*

---

### 15. Team Enablement — Internal Deployment Track `[active — added 2026-07-10]`

Everything required for a product & software engineering team to author and validate universes with Claude Code and Claude Cowork as the authoring surfaces. Engine-capability items below follow the standard development sequence (BUSINESS-RULES → self-model → meta → fixture → code); the self-model must describe each new tool capability in the same PR.

**Authoring instructions (prevention layer):** ✅ Complete (2026-07-11) — spec-repo `CLAUDE.md` template, Cowork project-instructions template, schema-derived authoring guide (`nsm_context.py guide`) with CI drift check (BR-G10), and both runbooks. See [CHANGELOG.md](CHANGELOG.md).

**Local tier (enforcement layer — no Docker; Pass 1–3 is stdlib + PyYAML):** ✅ Complete (2026-07-11) — `pyproject.toml` + three console entrypoints installable from a pinned tag; `docs/VERSIONING.md` release policy; PostToolUse hook generalized to spec repos; pre-commit hook template. See [CHANGELOG.md](CHANGELOG.md).

**PR gate:** composite Action ✅ Complete (2026-07-11) — `action.yml`; engine installed from an immutable wheel published per release; `contradicts` merge-block via branch protection. See [CHANGELOG.md](CHANGELOG.md).
- [ ] CI bot identity + write-back mechanics for `eval_result` nodes (Marionette output committed back to the spec repo — direct commit vs bot PR)

**Open schema decision — `rule.category` has no home for business logic** `[surfaced by Chronium, 2026-07-14]`

Every permitted `rule.category` value is a non-functional requirement: `accessibility`, `performance`, `physics`, `privacy`, `reliability`, `scalability`, `security`. The first real product to meet the validator wanted to express **business-logic** rules (`rule.booking-message-acknowledgement`, `rule.bundle-eligibility`) and the schema had nowhere to put them — two blocking Pass 1 findings, and the only thing standing between Chronium and a green Pass 1.

This is a genuine question about what a `rule.` node *is*, not a missing enum value. `rule.` was designed as the physics of the world — the NFRs that apply everywhere, declared once. Business logic is a different kind of claim, and admitting it to the same field may be the wrong move.

- [ ] Decide: extend `rule.category` with `business-logic` (schema bump, engine release, backfill), or hold the NFR boundary and model business rules another way (a distinct node type, or as `object` outcomes and scene preconditions). Resolve before the pilot — a real product hit this in its first hour, so the pilot team will too

**Ratification — Story Complete is the single signer** `[surfaced by Chronium 2026-07-16; DECIDED 2026-07-16; Priority 5]`

Chronium's ratification interview (`docs/ratification-interview.md`, branch `design/ratification-interview`) signs off a 252-node universe node by node. To do it, it had to build what the engine does not have: a per-node signature. `ratified: { by, on, sha }`, where `sha` is a content hash taken at signing time that excludes the `ratified` block itself — so re-signing never rots a signature, but a real content edit always does. The hash covers one node, so a late edit invalidates exactly that node's signature and nothing cascades.

The engine has no equivalent, and the gap is load-bearing. `status: active` asserts authoring completeness, not human approval — it means "not stub, not draft," so it is set by whoever wrote the file, including an agent, including in bulk. The worklist's `⚠ agent-modified since 2026-07-13` marker is the pilot tracking this by hand, in a generated file, because nothing in the schema records it. Every downstream claim rests on the graph being authoritative (`CLAUDE.md` § The Enforcement Principle; [VISION.md](VISION.md) § The Moat) — and validating the relationships between assertions nobody has verified is a weaker claim than the moat section currently makes. This is also the missing half of Goal #16 candidate #1: ingest derives a draft, ratification is how a human converts that draft into signed content at scale. Shipping ingest without it produces exactly the unverified-content pile that goal's own research finding measures.

**`ratified` is orthogonal to `status`; do not couple them.** Chronium's audit enforces *"`active` only if signed"* and opens with a step that flips every unsigned authored node to `draft`. That coupling is campaign scaffolding, not schema semantics: it exists to give a one-time 252-node push a burn-down list that reports `PENDING` for the remainder. The engine needs the signature, not the progress bar — and adopting the coupling would import two costs for nothing. The engine's `draft` already means *suppress some checks* (BR-R6, BR-ST5 downgrade stub references from block to warn), so the flip step would silently relax stub enforcement across a whole universe; and `active`-implies-signed would fail all eight universes here at once, none of which carries a signature. Kept orthogonal, `status` is untouched, adoption is additive, nothing goes red, and a universe starts signing one node at a time whenever it wants. The presence of the field *is* the ratification state — there is nothing to derive and no second source to keep in sync.

**Unsigned is not a violation; a stale signature is.** The only false claim in the model is a `ratified` block whose hash no longer matches the node it sits on — the file asserts a human approved this content, and this is not the content they approved. That blocks (BR-S19). An unsigned node is simply unsigned: reportable, not wrong. A repo wanting *"nothing merges unless signed"* expresses that in its own CI in one line; it is policy, and it belongs where the telemetry coverage split already put it (BR-T4 reports the number; the team sets the bar).

**Known limit, and it bounds the claim rather than blocking it:** the hash is a convention, not cryptography. It is trivially computable, so an agent instructed to sign nodes will sign them. It catches the real failure — content edited after approval — and honest drift; it is not proof a human was involved. Git authorship remains the actual audit trail. Chronium's mechanism has the same property.

**Decided 2026-07-16 — adopt, and the engine owns the signing.** Signing is not authoring. The human reads the node and decides; the engine records the decision and can later report that the record no longer matches. That is a deterministic operation on the graph, the same category as `nsm-validate` — and the engine is already designed to write to universes (`eval-writer.py` writes `eval_result.*` nodes back). Recording a signature is the same act as recording an eval result: the engine writing down a fact something else established. This does not reopen what was retired — the Obsidian plugin, the CMS, and the change-set model went because *deciding what a node says* belongs to the human and their harness. *Recording facts about the graph* was always the engine's. The line holds at deterministic graph operations (validate, serialize, ratify, eval-write); authoring stays where it was put.

**Why this is Priority 5 and not a Marionette rider.** Chronium is signing now — 11 nodes at 2026-07-16, ~240 to go, every signature computed by its own `node-hash.mjs` because the engine has no hash to call. Each one is a signature under a scheme the engine does not own, so when the engine ships its own the two must agree byte-for-byte forever, or the signatures break and the campaign is re-run. At 11, discarding them is free; at 252 it is the whole interview. The window closes a little with every node signed, which is what makes this urgent rather than merely correct.

**One fingerprint, two consumers.** BR-M6 (Marionette staleness: *"every `eval_result.*` node records a content hash of the scene's outcome block and declared `pass_threshold` at run time"* — `docs/ARCHITECTURE.md`) is the same primitive at a different scope: hash the content when a claim is made, compare later, distrust the claim if it drifted. BR-M6 protects *"the tests passed"*; BR-S19 protects *"a human approved this"*. Both are GAP, neither is built, so there is no legacy scheme to reconcile — define the canonicalization once now and Marionette consumes it for free at Priority 7. Define it twice and it is a drift surface in a repo that runs three tests to prevent exactly that.

**What needs to be built** (standard sequence — BR-S19 is already catalogued, so the next step is the self-model):

- [x] `docs/BUSINESS-RULES.md` — BR-S19 catalogued as GAP (PR #137)
- [ ] `universes/story-complete/` — the self-model must declare the signing capability before it is built; if it does not describe it, it is unspecced. New/updated `object.` node for the signer, and the scene(s) that exercise it
- [ ] `nsm/meta.schema.yaml` — `ratified: { by, on, sha }` as an additive optional field on every node type; schema version bump + changelog entry. Additive, so no backfill
- [ ] **Canonicalization spec** — exactly which bytes the hash covers, fixed once and permanently: key ordering, unicode normalization, line endings, float formatting, whitespace, and the exclusion of the `ratified` block itself. This is the only genuinely hard part, and it is hard because it is irreversible — changing it later breaks every signature ever written, for reasons nobody can reconstruct from the failure. Chronium solved it once in `tools/lib/node-hash.mjs`; translate the answer rather than derive a new one
- [ ] `nsm/test/test.stale-ratification-signature/` — the fixture, before the check
- [ ] Pass 1 check implementing BR-S19: a `ratified` block whose `sha` no longer matches blocks. An absent block is not a finding
- [ ] `nsm-ratify <node-id>` — the write command; the fourth console entrypoint alongside `nsm-validate` / `nsm-context` / `nsm-serialize`. Also `--unsign`
- [ ] Report unsigned coverage as an `inform` (N of M signed), mirroring BR-T4 — the engine reports the number, the consuming repo's CI sets the bar. *"Nothing merges unless signed"* stays policy, not rule
- [ ] Chronium migration: delete `node-hash.mjs` / `ratify-node.mjs` / `audit-ratification.mjs`, call the engine, re-sign the 11. Chronium already consumes the Python engine (`.story-complete.toml`, `universes_root = "universe"` — BR-G12), so this removes an implementation rather than adding an integration

**Deferred — the dependency-ordered worklist.** Chronium's `build-ratification-order.mjs` is a topological sort over the graph the validator already loads (objects ordered by inbound reference count). It is an optimisation against rework, not a correctness requirement — the per-node hash holds regardless of signing order. It stays in Chronium until a second consumer wants it, and may never move.

**Pilot:**
- [ ] Pilot universe: ingest one real product area via `/new-universe`; green Pass 1–3; forward-spec one live feature before implementation
- [ ] Two authoring workshops (PMs in Cowork; engineers in Claude Code consuming serializer slices + `nsm-context export`)
- [ ] Cowork connector decision: hosted MCP (then Supabase + Fly provisioning per Goal #10) vs sandbox-local (zero hosting) — prototype sandbox-local first
- [ ] Test-runner adapter selection for `eval-writer.py` — deferred until the pilot team's stack is known

**Governance prerequisite:**

*License — resolved 2026-07-11.* The repo is dual-licensed: engine under PolyForm Internal Use 1.0.0, schema/templates/docs under Apache-2.0. PolyForm explicitly grants internal business use, so **a colleague or company CI running the engine is now permitted by the license itself** — no bespoke grant letter is required for internal use. Reselling it, or offering it to third parties, still requires a commercial license. See [LICENSING.md](LICENSING.md).

*Ownership — still open, and it is the real blocker.*
- [ ] **Prior-inventions exclusion in the employment agreement.** Invention-assignment clauses typically claim work "related to the company's business." Deploying a personally-owned engine into an employer's core engineering process, without a written acknowledgment that Story Complete is pre-existing IP retained solely by Marc, creates ownership ambiguity that a permissive license does not fix — and arguably worsens, by removing the friction that would force the conversation. Secure this **before** the pilot, at offer stage, where it is a routine ask. Requires an employment-IP attorney; not a repo change.
- [ ] **Engine contribution policy.** A colleague fixing a validator bug on company time creates a company-owned commit inside a commercially-licensed engine. Either route all engine changes through Marc, or require a CLA. `docs/LICENSING.md` currently states that the engine accepts no external contributions — enforce that, or replace it with a CLA before the pilot, not after.

---

### 16. Context Substrate Landscape — Derivability and a Stronger Kernel `[from landscape research, 2026-07-12]`

Source: `docs/research/context-substrate-landscape.md` — a survey of adjacent approaches that organise context into a validated substrate for downstream consumers (spec-driven development tools, Palantir's Ontology, SHACL, policy-as-code, Pact, architecture fitness functions, Terraform, GSN assurance cases, EARS, dbt, agent-harness context files, neurosymbolic verification). It is the second landscape pass; Goal #14 is the first.

**What changed since Goal #14 was written.** Three findings, each with a direct roadmap consequence:

1. **Kiro now ships *derived* contradiction detection.** It auto-formalizes EARS acceptance criteria into SMT-lib and solves for satisfiability, catching inconsistency, incompleteness, and ambiguity (the last via semantic entropy across sampled formalizations). Story Complete's `contradicts` edge does not detect a contradiction — it records one the author already noticed. Kiro's own stated limitation is that it has no domain model of what is impossible, so it flags contradictions in situations that cannot occur. Story Complete *is* that domain model.
2. **Repository context files measurably do not pay for themselves.** A controlled study over 138 repositories found LLM-generated context files *reduced* agent success rates (−0.5% to −2%) at +20–23% cost; human-written ones helped by ~4% at up to +19% cost. Whole-universe context injection is on the wrong side of this result.
3. **The neurosymbolic literature is converging on Rule #1**, not obsoleting it. "LLM proposes, symbolic core disposes" is now the consensus architecture. The threat is therefore not that models learn to self-validate — it is that a competitor bolts on a stronger symbolic core. Reachability checking is a weaker kernel than satisfiability solving.

**The defensibility claim this research supports:** every other tool in the field validates one artifact at a time — Kiro within a single feature spec, Pact at a single integration point, ArchUnit within one codebase. Story Complete validates the relationships *between* artifacts. That ground is genuinely unoccupied. It stays defensible only if the graph becomes **derivable** rather than hand-authored, and the kernel becomes **stronger than reachability**. Stated in full as [VISION.md](VISION.md) § The Moat — the two conditions there are candidates #1 and #2 below; the rest of this list is improvement, not moat.

**Candidates, ranked. Sequencing not yet decided — see the note below.**

| # | Candidate | Borrowed from | Addresses | Effort |
|---|---|---|---|---|
| 1 | Universe ingest / graph derivation | Terraform `import`; Kiro auto-formalization | Authoring cost (the existential threat) | High |
| 2 | Derived contradiction detection (SMT) | Kiro deep spec analysis | Symbolic core strength | High |
| 3 | Task-scoped context export by default | Repository-context-file study; own `CLAUDE.md` | Authoring cost; context rot | Low |
| 4 | Selective validation (changed nodes + downstream closure) | dbt `state:modified+` | Gate latency → adoption | Low |
| 5 | Conformance ledger + `can-i-merge` | Pact Broker `can-i-deploy` | Turns Marionette from report into gate | Medium |
| 6 | Declarative rule language (genre profiles as data) | SHACL; Cedar's legibility | Platform vs. linter | High |
| 7 | Semantic entropy ambiguity gate | Kiro | Symbolic core strength | Medium |
| 8 | `assumption.` as a typed node | GSN / SACM assurance cases | The buyer's product-health report | Medium |
| 9 | Kinetic layer / node `exposures` | Palantir Ontology; dbt exposures | Impact analysis past the repo boundary | Medium |

**The two that change the trajectory:**

- [ ] **Universe ingest (#1)** — derive a draft universe from an existing codebase, issue tracker, and git history: every node `status: stub`, every inferred edge carrying a confidence score, every unresolved reference flagged. The human's job becomes *correcting a draft* rather than *authoring a graph*. Nobody hand-authors a typed graph for a product that already exists, and the policy-as-code adoption record shows precisely which of a 40-hour and a 40-minute onboarding cost gets adopted. **Note the overlap:** Goal #3b (OSS PRD ingestion), the Gherkin Bridge importer, and the Brownfield Test Suite Audit are all partial instances of this. Ingest is the general case those three are special cases of — a design decision is needed on whether to unify them.
- [ ] **Derived contradiction detection (#2)** — compile `preconditions`, `world_change`, and `rules_in_effect` into SMT-lib and solve for unsatisfiable configurations. A solver is deterministic, so this lives inside Pass 3 without touching Rule #1. It costs the "stdlib + PyYAML only" property (`z3-solver` is a real dependency) — that trade needs an explicit decision. This converts `contradicts` from a field an author fills in to a defect the engine *finds*.

**The two cheap wins — candidates for the Active Priority Stack:**

- [ ] **Task-scoped context export (#3)** — the six-step story-scoped read sequence in `CLAUDE.md` is already specified and is better than what `nsm-context export` ships. Make `--scope story.X` the default and full-universe export the exception.
- [ ] **Selective validation (#4)** — validate only changed nodes plus their downstream closure. Pass 2–3 are whole-graph operations (see Goal #10's note on incremental validation), so this is a *selection* optimisation over the loaded graph, not incremental validation in the Phase 5 stateful sense. Makes the merge gate fast enough to be invisible — the property that made architecture fitness functions stick where standalone validators died.

**Not yet decided:** whether #1 becomes its own phase, folds into Goal #3b, or supersedes the Brownfield Test Suite Audit; whether the `z3-solver` dependency is acceptable; and whether #3 and #4 are promoted into the Active Priority Stack ahead of the pilot (Priority 6). Logged here so the candidates are not lost, not to force a sequencing decision today.

**Positioning note:** the reference universes prove domain-agnosticism internally. To a VP Engineering evaluating a governance tool, `curse-of-strahd` as the largest universe in the repo carries a silent positioning cost. Worth a deliberate decision about the shop window rather than an accidental one.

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

- [ ] `tools/init-impl-project.py` — scaffolding script: accepts `--universe <name>` and `--output <dir>`; runs `nsm-context export`, copies `templates/CLAUDE.md`, creates `story-spec/`

---

### OpenSpec `[priority]`

- [ ] `--slice openspec` flag: emit per-capability `spec.md` files in OpenSpec SHALL-statement format derived from `scene.expected_outcomes[]`
- [ ] OpenSpec import utility: parse OpenSpec `spec.md` SHALL-statement files and scaffold `object.` nodes; output is draft nodes for author review, not auto-merged
- [ ] Story Complete + OpenSpec composition guide: "OpenSpec tells your AI what to change next; Story Complete tells your AI the full validated state of what exists."

### Gherkin Bridge

- [ ] Gherkin import utility: parse `.feature` files and scaffold scene nodes from Given/When/Then; output is draft scenes for author review
- [ ] Story Complete vs. BDD comparison guide: target: teams that tried Cucumber and found it brittle

### Brownfield Test Suite Audit `[far future — post Phase 6]`

**The thesis:** An existing test suite implicitly encodes a narrative state machine. Given/When/Then maps directly to `preconditions` / interaction / `expected_outcomes`. The `world_change` array is what BDD scenarios never declare explicitly but do implicitly assert. Extracting this hidden graph and running it through the validator surfaces structural problems the team cannot see by reading tests in isolation.

**What the audit produces:**

| Finding type | How it surfaces |
|---|---|
| Orphaned tests | Scenes whose preconditions no state-changing test produces — unsatisfiable in sequence |
| Redundant tests | Scene pairs sharing character + location + object with identical expected outcomes — `contrasts_with` violation |
| Contradictory tests | Two expected outcomes that cannot both be true — merge-blocked `contradicts` pairs |
| Coverage gaps | Story journeys with no scene coverage; objects exercised by no test |
| Spec drift | Tests that exist but belong to no authored story — test value is unmeasurable |

**Phases:**

- [ ] Extraction pass — parse test runner output (Cucumber JSON, Jest, RSpec) and scaffold draft scene nodes; `object` = capability under test, `primary_character` = actor/persona; `world_change` left as `stub` for human authoring
- [ ] Graph construction — infer `follows_from` edges from shared precondition state; flag edges that require human confirmation
- [ ] Spec overlay — if a Story Complete universe exists for the product, run Pass 3 coverage against it; emit gap report: which spec stories have no test coverage, which tests belong to no story
- [ ] `world_change` authoring pass — the only step requiring human judgement; a structured prompt assists the author in declaring what state each test scenario produces for downstream tests
- [ ] Case study — apply the full audit to one real test suite; publish: "We ingested the test suite for X. The graph found Y orphaned tests, Z contradictions, and W coverage gaps. Here is the product defect that shipped downstream."

**Note:** The `world_change` extraction is the hard part. Most test suites assert outcomes but do not declare the state transitions they produce. The extraction pass scaffolds the graph mechanically; the `world_change` authoring pass is the value-add layer that makes the graph analytically useful rather than just structurally present. This is the brownfield application of the Marionette concept — the implementation is already the marionette; this tool reads the strings.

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
