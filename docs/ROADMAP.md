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

## Repository Health

*Constant priority — reviewed on every PR cycle, not deferred to a scheduled pass.*

**This quarter:**
- [ ] `universes/curse-of-strahd` — promote the 5 stub objects (`object.barovia-roads`, `object.castle-domain`, `object.castle-entrance`, `object.refuge-sought`, `object.village-settlement`) when design is ready

**Deferred:**
- Arc node type (`arc.` prefix, `arcs/` folder) is in the schema and naming convention table but unused — deferred to Phase 5; natural introduction point is Marionette arc-level conformance checking
- `tools/serialize.py` — at ~375 lines; no further split needed until next extension

---

## Near-Term Goals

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

### 12. Lenny's Product Pass — Tooling Stack `[discuss]`

Lenny's Product Pass bundles $30K+ of AI and product tooling for $200–$400/year. Two tiers exist; each maps to a distinct phase of Story Complete's build. This section is a discussion agenda — decisions deferred to a dedicated session.

**Tier summary:**

| Tier | Price | Access model | Relevant to Story Complete |
|---|---|---|---|
| **Annual** | $200/year | First-come, first-served (~16/23 products) | Authoring, validation, infrastructure spine |
| **Insider** | $400/year | Guaranteed + dedicated code pool; exclusives | Full platform build: deploy, UI, AI authoring layer |

---

#### Annual Tier — The Authoring & Validation Stack

These tools cover the complete authoring-to-validation loop and the infrastructure spine for Phase 4.

| Tool | Story Complete use case | Phase relevance |
|---|---|---|
| **Cursor** | Primary authoring environment for NSM node files; schema autocomplete; `follows_from` reference checking | Now |
| **ChatPRD** | Convert existing PRDs to Story Complete node drafts; removes cold-start friction for new universe onboarding | Phase 4 (user onboarding) |
| **Granola** | Structure stakeholder meeting transcripts into scene frontmatter — character, location, object, preconditions | Now |
| **Warp** | Terminal for `validate.py`; AI assistant surfaces plain-English explanations of Pass 2/3 errors | Now |
| **Supabase** | Persistence layer: API key table, `usage_events`, validation run history, `eval_result` storage | Phase 4 (hosted service) |
| **Gumloop** | Batch validation workflows; fan-out Pass 4 reasoning module calls; aggregate coverage reports | Phase 4–5 |
| **Linear** | Issue tracking tied to scene IDs and validator errors; the self-model loop made operational | Now |
| **Perplexity** | Competitive positioning research; OSS PRD programme candidate discovery | Now |
| **Gamma** | Marionette report → investor/stakeholder deck; NSM concept explanation in presentation format | Phase 4 (distribution) |

**Annual tier verdict:** covers the viable MVP stack. Cursor + ChatPRD + Granola removes the blank-page problem; Supabase + Gumloop + Linear gives the platform its infrastructure spine; Gamma closes the distribution loop.

---

#### Insider Tier — The Full Platform Build (+$200/year)

The Insider-exclusive tools are the delta between "validator CLI with a compelling architecture" and "deployed SaaS product." Each maps to a specific Phase 4–5 capability gap.

| Tool | Story Complete use case | Phase relevance |
|---|---|---|
| **Railway** | Deploy the hosted MCP server and validator API; the runtime for GitHub Actions CI integration | Phase 4 (critical path) |
| **Lovable** | Build the web authoring surface (the Author tier of the three-surface offering); structured forms over JSON front-matter + graph view | Phase 4–5 |
| **Framer** | Marketing site; animated NSM graph demo; top-of-funnel for VP Eng / Head of Product buyer | Phase 4 (launch) |
| **Factory** | Code generation from validated NSM spec; execution connector bridge (scene → test scaffold, Gherkin, API contract) | Phase 6 |
| **Amp** | Agentic coding for Story Complete itself; write-validate-fix loop for new validator passes | Now / Phase 4 |
| **Manus** | Autonomous universe bootstrapping; domain research → character/location prose → first-pass scene list | Phase 4 LLM authoring layer |
| **Canva Business** | NSM graph diagrams, node type cards, "spec as CI" architecture visuals; polished visual vocabulary | Phase 4 (distribution) |
| **ElevenLabs** | Narrated Marionette report briefs; audio walkthrough of a universe's story graph; Lenny-style podcast content | Phase 5 (Marionette) |
| **Magic Patterns** | UI component library for the authoring interface: node type forms, connection editor, validation error display | Phase 4–5 |
| **Mobbin** | Reference UI patterns for graph visualization, node editing, validation error surfaces | Phase 4–5 design |

**Highest-leverage Insider combo:** Railway + Lovable + Framer together deliver the three-surface offering (Author → Validate → Report) without a full engineering build. These three tools alone justify the $200 delta over Annual.

---

#### Discussion Agenda

- [ ] Confirm the Annual tier is the right immediate entry point (Phase 4 priority: Supabase + Gumloop + Linear)
- [ ] Decide whether Railway replaces or supplements Fly.io as the Phase 4 deployment target (see Goal #10)
- [ ] Evaluate Lovable vs Next.js for the Universe Management Portal (Goal #11) — Lovable accelerates build; Next.js preserves flexibility
- [ ] Assess Factory as the Phase 6 execution connector implementation path vs bespoke `serialize.py` slices
- [ ] Determine whether Insider tier is worth activating now or deferred to Phase 5 Marionette launch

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
