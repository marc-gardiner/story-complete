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

## Repository Health

*Constant priority — reviewed on every PR cycle, not deferred to a scheduled pass.*

Items surfaced by health checks (2026-05-19, 2026-05-21, 2026-05-22), ordered by priority.

**Immediate:**
*(All immediate items resolved.)*

**This quarter:**
- [ ] `universes/curse-of-strahd` — promote the 5 stub objects (`object.barovia-roads`, `object.castle-domain`, `object.castle-entrance`, `object.refuge-sought`, `object.village-settlement`) when design is ready

**Deferred (document, do not delete):**
- Arc node type (`arc.` prefix, `arcs/` folder) is in the schema and naming convention table but unused across all active universes — deferred to Phase 4; LLM authoring layer is the natural introduction point for arc-level planning
- `tools/serialize.py` — slice definitions extracted to `tools/_slices.py`, frontier computation to `tools/_frontier.py`; serialize.py is at ~375 lines; no further split needed until next extension

---

## Platform vs. Product Split `[decision pending]`

Story Complete has two distinct layers that warrant separate roadmaps and eventually separate repositories.

**Platform** — the graph engine. Open source, developer-facing, no UI. Everything in `nsm/` and `tools/` belongs here: the schema, the validator, the serializer, Marionette, CI templates, and the reasoning module registry. The platform is the validated contract surface that any harness, IDE plugin, or CI system can consume.

**Product** — the authoring experience. Paid, user-facing. The Obsidian plugin, Web CMS, natural language chat interface, and community features are product-layer surfaces that *consume* the platform. Each may eventually live in its own repository.

**Current state:** This repository *is* the platform repo. The roadmap intermixes platform work (validator passes, schema versions, Marionette) with product work (Obsidian plugin waves, Web CMS, marketing). As product surfaces grow, this intermixing will create confusion about what is open-sourced, what is licensed, and what external contributors can depend on.

**Decision needed:**
- [ ] Formally designate `story-complete` as the platform repo; begin treating `nsm/` and `tools/` as its stable public API
- [ ] Split this ROADMAP.md into `ROADMAP-platform.md` and `ROADMAP-product.md`; product roadmap moves with (or lives in) each product surface repo
- [ ] Establish versioning discipline: the platform has a version; product surfaces declare which platform version they require

This decision does not require immediate repo reorganization. The split can be made in the roadmap first, then reflected in repo structure when the first product surface (Obsidian plugin) is ready to live independently.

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

**Content pipeline deliverables:**

| Deliverable | Purpose | Target |
|---|---|---|
| Product name: **Story Complete** ✅ | Single public-facing brand | Decided |
| Tagline: *"If you can't tell a coherent story..."* | Consistent anchor across all posts | Before first article publishes |
| Piece 1: Flat Backlog Problem | Claim-staking: name the failure mode | LinkedIn + Substack |
| Piece 2: What a Story Complete model is | Claim-staking: name the artifact | LinkedIn + Substack |
| Piece 3: Integrity Testing for Products | Claim-staking: name the methodology | LinkedIn + Substack |
| Piece 4: Story Complete as AI Contract | Forward-staking: the destination | LinkedIn + Substack |

The GitHub repository is the reference implementation. The articles drive readers to it. The validator is the primary artifact — it gets run, forked, and argued with.

---

### 2. Product Design as the Primary Genre

The `product-spec` genre profile is the flagship. Every other genre is a proof of domain-agnosticism.

**The integration position (decided):** Story Complete produces the validated input. Existing AI harnesses generate the artifacts.

The story graph already encodes everything downstream disciplines need — bounded contexts, event flows, NFR contracts, character emotional states, success and failure states, micro-copy direction. That information belongs in the validated spec graph precisely because it was validated there. Generating architecture briefs, UI design briefs, Jira tickets, or Gherkin suites from a validated universe is an orchestration problem, and existing AI harnesses (Claude Code, Cursor, LangGraph, and equivalents) already solve orchestration better than a bespoke connector would.

**The right investment is making `serialize.py` the best possible handoff surface:**

| Artifact | Produced from | Consumer |
|---|---|---|
| Stakeholder narrative summary | Story + scene prose | PM, exec, customer |
| Architecture brief | Objects, follows_from, rules, owned_by | Engineering lead via AI harness |
| UI design brief | Character states, expected outcomes, location atmosphere, emotional arc | Designer via AI harness |
| Jira epic/story structure | Story → scene → expected outcomes | Delivery team via AI harness |
| Gherkin test suite | Scene preconditions → Given, interaction → When, outcomes → Then | QA via AI harness |
| `eval_result` record | Validation run output | Audit trail |

**Named integration target:** OpenSpec is the primary example of the change-proposal layer that Story Complete's validated graph feeds. OpenSpec proposes what to add or modify next; Story Complete validates whether the whole graph remains satisfiable, covered, and coherent after the change. See **Ecosystem Integrations** for the `--slice openspec` implementation and composition guide.

**Goal #5 (architecture-brief and ui-brief modules) is retired.** Story Complete is the validated contract you feed to your AI harness — a stronger thesis because it is humble about scope and precise about the irreplaceable part.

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

### 3b. OSS PRD Testing Program `[planned]`

**The thesis:** Public product requirement documents for real open source projects can be ingested into Story Complete and validated. The incoherence the validator surfaces — orphaned preconditions, unsatisfiable preconditions, contradicting scenes, uncovered objects — is almost certainly upstream of downstream product defects: confusing UX, regressions, features that conflict in practice. Demonstrating this on public documents creates a concrete, falsifiable value proposition.

**Two goals in parallel:**
1. **Platform stress test** — do the importer utilities and validator handle real, messy, non-NSM-authored requirements without crashing or producing false-pass results?
2. **Value proposition demonstration** — can we find a documented product defect or user confusion and trace it to an incoherence that Story Complete would have caught at spec time?

**Candidate OSS sources** (all have public specs/PRDs in GitHub):

| Repo | Why it's useful | Spec format |
|---|---|---|
| `supabase/rfcs` | Formal RFC process; many accepted/rejected proposals with rationale; contradictions between RFCs are findable | Markdown RFCs |
| `calcom/cal.com` | Feature requests routinely contain informal PRDs with preconditions; shipped features have known UX confusion post-release | GitHub issue PRDs |
| `PostHog/posthog` | Detailed feature specs in GitHub discussions; product has pivoted multiple times leaving orphaned intent | GitHub discussions + design docs |
| `planetscale/discussion` | Database workflow product; strong NFR content (consistency, availability tradeoffs) that maps directly to `rule.` nodes | GitHub discussions |
| `excalidraw/excalidraw` | Collaboration feature specs; whiteboard domain has rich character-state transitions | GitHub issues |
| `openapi-specification` (OAI) | Spec for specs — recursive test of whether a spec document is itself coherent under NSM | Markdown spec |

**Program phases:**
- [ ] Select one candidate; manually author a minimal NSM universe from its public PRD (character = user role, object = capability, scene = interaction); validate; document what the validator surfaces
- [ ] Identify one shipped user-facing issue (bug report, community complaint, design post-mortem) in that project that traces to a spec incoherence the validator would have caught
- [ ] Write the case study: "We ingested the public spec for X. The validator found Y. Here is the product defect that shipped downstream." Publish as content piece tied to the Flat Backlog Problem article (Goal #1)
- [ ] Extend the Gherkin Bridge importer to handle OpenSpec and GitHub issue PRD formats as a second ingestion path, reducing manual authoring cost for subsequent candidates
- [ ] Build a repeatable ingestion template: `templates/oss-prd-import.md` — a structured prompt that maps informal PRD prose to NSM node fields; reduces the time from "found a public PRD" to "running the validator" from hours to minutes

**What success looks like:** At least two case studies published before Phase 2 plugin launch. Each case study ends with "and here is what a Story Complete universe for this product would look like" — the reference universe lives in `universes/` under the program's tag.

---

### 4. Chronium

Model Chronium as a complete Story Complete universe. Source material and universe files live in `.untracked/` and are excluded from the public repository.

**Why this matters:** This is the first private, large-scale product-spec universe. It validates that Story Complete scales from POC to production product scale, and exercises the `--path` flag on both `validate.py` and `visualize.py` for working with untracked universe material.

- Phase 3 — Full Scene Coverage (planned)

---

### 5. ~~Architecture and UI Design Skill Integration~~ — Retired (generation); superseded by Marionette (validation)

**Decision:** `module.architecture-brief` and `module.ui-brief` are not being built inside Story Complete. Story Complete does not generate artifacts — AI harnesses do. See Goal #2 for the full position statement.

**What is not retired:** conformance *validation* of harness-generated architecture and UI artifacts against the spec graph. That is the Architecture Validator and UI Design Validator arms of Marionette (Goal #9) — a different capability with a different boundary.

---

### 6. Governance Definition of Done

> **A new contributor can follow any precondition chain, identify its satisfying world_change, and understand the character's state at each scene without asking a human.**

This is testable. After any new universe is published, select a scene a first-time reader might arrive at without prior context. Verify that all referenced nodes, character states, and precondition sources are resolvable within two connection hops using only the node files. If they are not, the spec has a gap — not the reviewer.

---

### 7. Narrative Integrity Framework ✅ Complete

Four deterministic structural checks derived from narrative theory frameworks (Greimas, Propp, Dramatica, Genette), applied as Pass 3 rules. Schema additions (A1–A4), integrity rules (B1–B7), node backfill (C1–C5), and test fixtures (D1–D7) all shipped in Phase 3. See CHANGELOG.md for details.

---

### 9. Marionette — The Spec-Driven Validation Triad

**The thesis:** The Story Complete universe is the single source of truth for what an implementation must do, how it must be structured, and how it must be experienced. Marionette is the name for the three conformance validators that check generated artifacts against that source of truth. AI harnesses generate; Marionette validates. The implementation is the marionette.

**Three arms. One graph.**

| Arm | Validates | Primary graph material |
|---|---|---|
| **Test Suite Validator** | Does the test suite cover what the spec declares? | `scene.expected_outcomes`, `pass_threshold`, `rules_in_effect`, `world_change[].sets`, `contrasts_with` |
| **Architecture Validator** | Does the service structure match the object graph? | `object.depends_on`, `object.outcomes`, `rule.assertion`, `follows_from` chains |
| **UI Design Validator** | Does the UI surface what the spec declares observable? | `object.exposes`, `character_state`, `location.spine_function`, `scene.expected_outcomes`, `location.leads_to` |

**Distinction from retired Goal #5:** Goal #5 retired the idea of Story Complete *generating* architecture and UI briefs — that is the harness's job. Marionette is about *validating conformance* of harness-generated artifacts against the spec. Generation lives outside; validation lives here.

---

#### Test Suite Validator

Every scene is a fixture. The validator reads the graph and checks that the implementation's test suite covers what the spec declares — in the right order, at the declared pass threshold, against the declared NFRs.

**Determinism layers:**

| Layer | What is deterministic | Dependency |
|---|---|---|
| **1 — Structure (~100%)** | Test inventory (one test per scene), suite grouping by story, execution order from `follows_from` topological sort, `pass_threshold` injection, `severity: blocking` vs `warning` split | Scene and story nodes |
| **2 — Setup/teardown (~90%)** | Arrange phase from typed preconditions `{ source, outcome }` chained topologically; teardown from `world_change[].sets` key→value reset | `world_change[].sets` discipline from spec authors |
| **3 — Assertion bodies (~60–80%)** | `## Expected Outcomes` list parsing; severity-tagged assertions; adversarial pairing from `contrasts_with` | Structured outcome authoring (parseable format already partially in schema) |
| **4 — Semantic assertions (AI-assisted)** | Prose-to-executable assertion translation; adversarial input generation from `## When It Goes Wrong` | `module.adversarial-case-generation` (Phase 6 planned) |

**The feedback loop:** The test runner writes `eval_result.*` nodes back into the universe. Pass rate vs `pass_threshold` is a first-class graph signal. A failing `eval_result` on a scene that other scenes depend on via `follows_from` propagates a coherence warning upstream. The spec defines done; the runner reports against it.

**What needs to be built:**
- [ ] `tools/test-suite-validator.py` — reads serialized universe graph; emits one test stub per scene (file named by scene ID); injects: setup chain (from typed preconditions), assertions (from `## Expected Outcomes` structured parse), adversarial cases (from `## When It Goes Wrong` structured parse), NFR checks (from `rules_in_effect` + `rule.assertion`), pass threshold
- [ ] `tools/eval-writer.py` — accepts test runner output; writes `eval_result.*` nodes back to the universe; fields: `scene_id`, `run_date`, `pass_rate`, `threshold`, `result`, `outcome_detail[]`
- [ ] Structured outcome format spec — parseable `## Expected Outcomes` format (outcome + severity + optional `assertion_expression`) that keeps prose human-readable while enabling Layer 3 determinism; schema advisory, not a required field change
- [ ] Regression fixture: `test.test-suite-validator-three-pigs` — golden output for the Three Little Pigs universe; confirms generator produces correct stubs deterministically across schema versions

**Schema investments that increase determinism:**
- `world_change[].sets` (already in v1.6) — use consistently to enable machine-readable teardown
- `outcome.assertion_expression` (proposed) — optional structured form alongside prose the validator can execute directly without LLM translation

---

#### Architecture Validator

Checks whether an implementation's service architecture conforms to the object graph. The object decomposition is the bounded context decomposition; the dependency graph is the deployment dependency order; the outcome map is the event contract surface.

**Determinism layers:**

| Layer | What is deterministic | Dependency |
|---|---|---|
| **1 — Boundary mapping (~90%)** | Service names against `object.*` IDs; dependency edges against `object.depends_on`; published contracts against `object.outcomes` keys | Architecture manifest keyed by object node ID |
| **2 — NFR conformance (~80%)** | `rule.assertion` values are measurable statements; checking implementation satisfies them requires integration with observability/monitoring | `rule.assertion` structured form + external metrics |
| **3 — Scope conformance (~60%)** | Does this service's scope match the object node's declared responsibility? | `module.architecture-conformance` (reasoning module, planned) |

**What needs to be built:**
- [ ] Architecture manifest format spec — a structured, machine-readable description of services, their dependencies, and their event contracts; each service entry maps to an `object.*` node ID; format: JSON or YAML
- [ ] `tools/architecture-validator.py` — reads serialized universe graph + architecture manifest; checks service boundaries against object nodes, dependency direction against `depends_on`, event contracts against `object.outcomes`, NFR satisfaction against `rule.assertion`
- [ ] `module.architecture-conformance` — reasoning module for semantic scope checks: "does this service boundary match this object node's declared responsibility?"
- [ ] `--slice architecture` enhancement on `serialize.py` — ensure the architecture slice emits all fields needed by the validator (outcomes, depends_on, rule assertions, follows_from chains)

---

#### UI Design Validator

Checks whether a UI design conforms to the spec's declared observability, navigation, error coverage, and emotional state model. Harnesses generate screens from the graph; this validator checks what was generated against what was specified.

**Determinism layers:**

| Layer | What is deterministic | Dependency |
|---|---|---|
| **1 — Observability conformance (~90%)** | Does the screen expose all outcomes in `object.exposes`? Does it expose nothing absent from `object.exposes`? | UI manifest keyed by scene node ID; `object.exposes` populated |
| **2 — Navigation conformance (~85%)** | Does the navigation graph match `location.leads_to`? Are all `follows_from` transitions reachable from the UI? | UI manifest includes navigation edges |
| **3 — Error coverage (~75%)** | Does the UI handle the cases in `## When It Goes Wrong`? Structured parse of adversarial section | Structured adversarial format (shared with Test Suite Validator) |
| **4 — Emotional alignment (AI-assisted)** | Are visual and copy cues appropriate for `character_state` at this scene? | `module.ui-conformance` (reasoning module, planned) |

**What needs to be built:**
- [ ] UI design manifest format spec — a structured description of what each screen exposes, how it navigates, and what error states it handles; each screen maps to a `scene.*` or `location.*` node ID
- [ ] `tools/ui-validator.py` — reads serialized universe graph + UI manifest; checks observability against `object.exposes`, navigation against `location.leads_to`, error coverage against `## When It Goes Wrong`, outcome completeness for `severity: blocking` outcomes
- [ ] `module.ui-conformance` — reasoning module for semantic checks: emotional tone alignment with `character_state`, micro-copy appropriateness against `location.atmosphere` and `character_state.expectation`
- [ ] `--slice ui` enhancement on `serialize.py` — ensure the UI slice emits all fields needed by the validator (exposes, character states, location atmosphere, spine_function, navigation edges)

---

**Implementation project entry point:** `templates/CLAUDE.md` + `story-spec/` convention. See **Implementation Project Templates** in Ecosystem Integrations.

---

### 10. Hosted Platform API and MCP Server `[planned — Phase 4]`

**Architecture direction:** Story Complete is hosted on Supabase. The platform exposes two interfaces over the same engine: a REST API for programmatic access and an MCP server for AI agents. Both are authenticated by API key. Both are backed by the same Supabase-managed database.

The MCP server is not only a human distribution channel (Claude Desktop, one-click setup — see VISION.md). It is also the native interface for AI agents — Claude Code, Cursor, CI pipelines — that call Story Complete tools as part of their own workflows. An agent configures the hosted MCP endpoint and an API key; from that point it can validate, serialize, export context, and run Marionette reports exactly as the CLI does today, without shipping the CLI alongside every project.

**Design principle — prompt delegation:**

Story Complete never calls an LLM. When a tool response requires LLM reasoning (Pass 4, node scaffolding, contradiction resolution, INVEST/SPIDR narrative feedback), the MCP server returns a structured delegation prompt alongside the deterministic output. The calling agent — Claude Code, Cursor, or any MCP client — executes that prompt locally using its own model and its own tokens. Story Complete supplies the guardrails; the agent supplies the intelligence.

This is not a cost optimisation. It is the architecture. The server has the graph context it needs to construct a precise, schema-aware prompt. The agent has the LLM, the local file context, and the user's intent. Delegating back keeps both sides doing what they are best at.

MCP supports this natively via the `sampling` capability (`createMessage` requests from server to client). For clients that do not implement sampling, the same pattern works as a `next_prompt` field in the tool response — a structured instruction the agent executes in the next turn. Both paths produce identical outcomes: the LLM call happens on the client side, at the client's cost, with no credential sharing and no server-side inference budget.

**Two tiers, one server:**

| Tier | Auth | Capabilities | Cost model |
|---|---|---|---|
| **Local / Open Source** | None | Validate (Pass 1–3), serialize, export context — runs against local files | $0, self-hosted |
| **Hosted / API** | API key (Supabase-issued) | Same + Pass 4 reasoning, Marionette reports, hosted universe storage | Free tier / Pro / per-call API |

The open source MCP server (local, no auth) is the adoption channel — configure it in Claude Code once, it works against local universe files. The hosted API key is the conversion point — when an agent needs a Marionette report or Pass 4 reasoning, it hits the hosted endpoint. The gate follows the cost structure exactly as specified in VISION.md.

**MCP tools inventory** (maps directly to current CLI commands):

| MCP Tool | Response type | CLI equivalent | Tier |
|---|---|---|---|
| `validate_universe` | Deterministic errors + optional delegation prompt for Pass 4 | `nsm/validate.py` | Free (local) / Hosted |
| `serialize_universe` | Deterministic graph JSON | `tools/serialize.py --slice <slice>` | Free (local) / Hosted |
| `export_context` | Deterministic context package | `tools/nsm_context.py export` | Free (local) / Hosted |
| `get_schema` | Deterministic schema content | `nsm/meta.schema.yaml` contents | Free |
| `marionette_test_suite` | Deterministic conformance report | `tools/test-suite-validator.py` | API key required |
| `marionette_architecture` | Deterministic conformance report | `tools/architecture-validator.py` | API key required |
| `marionette_ui` | Deterministic conformance report | `tools/ui-validator.py` | API key required |
| `scaffold_node` | Proposal → validate → write loop; agent submits structured JSON proposal, server synthesises node file, runs Pass 1, returns result or field errors | `tools/scaffold.py` (Phase 4) | Free |
| `propose_edit` | Partial update to an existing node; merges field patches, runs Pass 1 + Pass 2 reference check, writes on pass | `tools/scaffold.py` (Phase 4) | Free |
| `resolve_contradiction` | Graph analysis + delegation prompt (resolution options with rationale) | (Phase 4 authoring layer) | Free |
| `review_story` | Graph analysis + delegation prompt (INVEST/SPIDR narrative feedback) | (Phase 4 authoring layer) | Free |

**The tier gate is a single rule: any server-side token consumption is a paid feature.**

- Deterministic operations (Python, no LLM) → free
- Delegation prompts (server constructs prompt, agent runs it locally) → free; Story Complete pays no tokens
- Server-side LLM call (Pass 4 reasoning, AI-assisted Marionette layers) → paid; requires API key

This gate is principled, not arbitrary. It follows the cost structure exactly: Story Complete only charges for what it pays for.

**API key model:**
- Keys are issued per-organization via the Story Complete dashboard
- A key carries a tier attribute (free / pro / api) and a usage quota
- Keys are scoped to a workspace; a workspace maps to one or more hosted universes
- CI/CD pipelines and Claude Code configurations store the key in the environment; Story Complete never sees the implementation code

**Open question — universe ownership model (load-bearing decision):**

There are two architecturally distinct models. The choice determines whether Supabase stores universe content or whether it stores only keys and usage records:

| Model | How it works | Implication |
|---|---|---|
| **Agent-sends-content** (stateless) | Agent reads local universe files, sends content in each MCP call; server validates and returns results; no universe stored server-side | Supabase = auth + billing only; server is stateless; local files remain canonical |
| **Hosted-universe** (stateful) | Universes live in Supabase; agent references a `universe_id`; server reads from storage, validates, returns results | Supabase = auth + billing + universe storage; enables multi-agent access, history, diff, Marionette report trails |

These are not mutually exclusive: the API could accept either a `universe_id` (hosted) or inline `universe_content` (stateless). But the stateful model requires the hosted-universe storage architecture described in VISION.md and ROADMAP Phase 4. The stateless model can ship much earlier and with zero storage cost.

**Recommended sequencing:**
- [ ] Phase 3 (now): Open source local MCP server — wraps existing `validate.py`, `serialize.py`, `nsm_context.py`; no auth, no hosted component; Claude Code can configure it against local files today
- [ ] Phase 4: Hosted API + API key issuance — stateless model first (agent sends content, server validates); Supabase stores keys and usage only
- [ ] Phase 4+: Hosted universe storage — migrate to stateful model; enables report history, diff, multi-agent access to a shared universe

**What needs to be built (Phase 3 now):** ✅ Complete
- [x] `tools/mcp_server.py` — wraps existing CLI tools as MCP tools using the MCP Python SDK; no auth required; runs locally; targets Claude Code and Cursor as primary consumers
- [x] MCP configuration docs: `docs/MCP.md` — Claude Code `settings.json` snippet, Cursor MCP config snippet, one-command local server start

**What needs to be built (Phase 4):**
- [ ] `Dockerfile` — production image: Python base, install `requirements.txt`, expose MCP server over HTTP/SSE transport (not stdio)
- [ ] Deployment configuration — provider-agnostic; target platform TBD; must support environment variable injection for Supabase credentials and API key secrets
- [ ] GitHub Actions deploy workflow — triggered on push to `main`; gates on `python nsm/validate.py --test` passing; builds image and deploys to hosted environment
- [ ] Supabase project setup for hosted platform (separate from any per-user CMS Supabase)
- [ ] API key issuance flow: dashboard UI + Supabase `api_keys` table + usage tracking
- [ ] API key auth middleware on the hosted server — validates key on each tool call; rejects with structured error if missing or expired
- [ ] Marionette tools behind key auth middleware
- [ ] Usage metering: calls per key per month, emitted to Supabase for billing tier enforcement

---

### 8. SDD Ecosystem Positioning

**Positioning claim (decided):** Story Complete is a spec-driven development tool differentiated by semantic graph integrity — satisfiability checking, reachability, coverage enforcement, and narrative framework rules — that lightweight SDD tools do not provide. The claim is not "better than OpenSpec"; it is "the validation layer that makes SDD guarantees computable."

**The composition model (decided):** OpenSpec and Story Complete occupy adjacent layers. OpenSpec operates at the change-proposal layer (what to add or modify next, per-capability delta specs). Story Complete operates at the validation layer (is the whole graph still satisfiable, covered, and coherent?). They compose; they do not compete.

**Content and feature decisions evaluated against this claim:**
- Does this feature make graph integrity guarantees more computable? → build it
- Does this feature duplicate what a delta-first SDD tool already does well? → validate instead of replace
- Does this content piece name the failure mode that graph integrity solves? → publish it

---

## Phase 3 — Validation Pipeline `[active]`

*Make cross-file consistency deterministic. Make validation runnable. Prepare universes for AI consumption.*

**AI-Ready Universe Format:**

- `tools/serialize.py` — **complete**: reads all universe markdown files, parses JSON headers and full prose, builds explicit edge list, outputs `{universe}.json`; flags: `--resolve-templates`, `--compact`, `--format jsonl`, `--slice` (architecture/ui/gherkin/stakeholder), `--path`, `--output`, `--list`. `--frontier` flag retired.
- `tools/nsm_context.py` — **complete**: `nsm-context export` command; authoring agent context package; character state continuity map, satisfiable world state map, graph gap analysis (5 gap types), schema quick reference; `--format md` (default) or `--format json`; sized for system prompt injection.
- `--slice openspec` and external tooling connectors → see **Ecosystem Integrations**

**Validation layer taxonomy:**

| Layer | Scope | Determinism | Failure signal |
|---|---|---|---|
| **Layer 1 — Graph structural** | Universe-agnostic. Schema conformance, reference resolution, coverage, cycles, variable injection. | Full | "node X, field Y, broken reference Z" |
| **Layer 2 — Universe fixture** | Universe-specific. Named assertions in `universe.` node. | Full | "assertion ID FAILED: subject, field, actual value found" |
| **Layer 3 — Domain logic** | Story-level correctness. Narrative coherence, character consistency. | Auditable (Pass 4) or Full (if encoded in Layer 2) | Pass 4 reasoning output with logged context |

**Pass 1 — Structural** — **complete**

**Pass 2 — Reference Resolution** — **complete**

**Pass 3 — Semantic Graph** — precondition satisfiability, reachability, world change closure, circular `follows_from` detection, all coverage checks, INVEST, SPIDR, cross-story coherence, deep arc health checks, decision_log, spec root-cause traversal, milestone coherence (3.13/3.14), QUS conflict detection (3.15) — **complete**

**Genre-aware pass execution:** — **complete**: `scoped_overlay: true` + `--perspective <tag>` for tag-based node filtering; `--genre-report` table of active/suppressed checks per genre profile

**Pass 4 — Universe Fixture Assertions** — **complete**

**Chronological roadmap coherence:** ✅ Complete (schema v1.6)

**QUS conflict-free proactive contradiction detection:** ✅ Complete (schema v1.6, check 3.15)

**Variable resolver:** ✅ Complete (`_check_variable_injection` in `_common.py`, Pass 2 warn on broken `{{scope.field}}` tokens)

**Instrumentation registry validation** — **complete**

**Python tooling unit tests** — **complete**

**QUS conflict-free proactive contradiction detection:** ✅ Complete (schema v1.6, check 3.15)

**Phase complete when:** the validation pipeline runs from the command line against all universes, produces a pass/fail report with specific failure locations including instrumentation coverage warnings, and a GitHub Actions workflow file exists that can be dropped into any universe repository.

---

## Architectural Diagramming

Three scopes share the same underlying need: making Story Complete's structure visible. The universe graph export tool is the prerequisite for the Obsidian rendering surface.

### Universe Graph Export

Generate Mermaid diagrams from a validated universe — scenes, precondition edges, `world_change` transitions, story flows, and character state progression. Output is static Mermaid markdown consumable by any renderer.

- [ ] `tools/visualize.py --format mermaid`: emit a Mermaid `flowchart` or `stateDiagram-v2` from the validated universe graph; flags: `--universe`, `--story` (single story subgraph), `--path`, `--output`
- [ ] Story-scoped subgraph: `--story <id>` renders only the scenes and edges belonging to that story, with precondition sources resolved one hop out
- [ ] Character state timeline: `--character <id>` renders `character_state` → `character_state_after` transitions across all scenes in story order
- [ ] Regression fixture: add `test.mermaid-output-three-pigs` to the fixture corpus; golden output checked deterministically

### Architecture Docs

Mermaid diagrams in `docs/` describing Story Complete's own architecture — not inferred from code, authored and maintained as first-class documentation.

- [ ] Validator pipeline diagram: Pass 1 → Pass 2 → Pass 3 → Pass 4 → Pass 3.5 flow with failure signals at each boundary
- [ ] Tooling pipeline diagram: `validate.py` → `serialize.py` → `nsm_context.py` → consumer (AI harness / Obsidian / CI) data flow
- [ ] Node type relationship diagram: all node types, their required fields, and the connection types permitted between them

### Obsidian Graph View

Mermaid rendering inside the Obsidian plugin as an alternative to the Cytoscape.js graph panel — lower dependency weight, works in any Obsidian theme without a separate canvas plugin.

- [ ] Story subgraph panel: renders the active story's scene graph as a Mermaid diagram in a side pane (depends on Universe Graph Export tool)
- [ ] Character state view: renders the active character's state timeline as a `stateDiagram-v2` (depends on Universe Graph Export tool)
- [ ] Toggle between Mermaid and Cytoscape views (Cytoscape remains the full-universe view; Mermaid is the story/character scoped view)

---

## UI Layer

Two authoring surfaces share the same validated graph. Phase gates are hard: Wave 2 of the Obsidian plugin requires Phase 3 validation pipeline; Wave 3 requires Phase 4 LLM layer; the Web CMS requires Phase 4 infrastructure.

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
- [ ] Category definition article: "Why Spec-Driven Development Needs a Graph" — **priority-raised: publish before or alongside Phase 2 plugin launch**; the SDD category is being actively defined by adjacent tools; Story Complete's graph integrity claim must be in the room before the category solidifies

**Wave 2 — ships when Phase 3 (Validation Pipeline) is ready:**
- [ ] Validation results surfaced as inline callouts (Pass 1–3 results per node, without leaving Obsidian)

**Wave 3 — ships when Phase 4 (LLM Authoring Layer) is ready:**
- [ ] LLM authoring assistant accessible from within Obsidian editor

### Phase 4 — Web CMS `[planned]`

*Web-based collaborative authoring environment. Architecture: markdown editor with git backing, not database-backed.*

**Persistence model:** CMS surface reads and writes markdown files. Git handles concurrency, transactions, history, rollback, and blame. NSM validator runs pre-commit. Markdown files remain canonical source of truth; derived `{universe}.json` is regenerated post-validation. No database required; no infrastructure to manage beyond managed Postgres (see Production Infrastructure).

**Infrastructure:**
- [ ] Set up Supabase project (free tier initially)
- [ ] Implement Postgres schema (nodes, edges, audit_log, branches tables)
- [ ] Build web CMS backend (FastAPI or Django)
- [ ] Deploy to serverless (Railway, Render, Fly.io)
- [ ] Implement markdown export pipeline (CMS → markdown → GitHub)
- [ ] Implement branching UI (draft/publish workflows in CMS)
- [ ] Implement BYOK flow: users connect their own Supabase credentials to CMS

**Demo sandbox (try-before-you-buy):**
- [ ] Create separate demo Supabase project; pre-load with Three Pigs + Career Compass
- [ ] Build sign-up flow: user email → auto-create demo account → CMS access
- [ ] Implement 30-day trial expiration (Supabase auto-deletes after trial)
- [ ] Implement import flow: when user brings own Supabase account, import demo data
- [ ] Build "Upgrade" messaging: "Keep your work — bring your own Supabase account"

**Marketing (at Phase 4–5 boundary):**
- [ ] Ship marketing video (3–4 min screencast): problem statement → methodology demo → validator in action → AI integration → call-to-action
- [ ] Post to: Product Hunt, Hacker News, /r/ProductManagement, /r/ObsidianMD
- [ ] Embed on landing page

### Phase 5 — Community Plugin `[planned]`

Schema-guided node authoring wizard, inline Pass 1–3 validation, Cytoscape.js universe panel in Obsidian, confidence propagation heatmap. See [VISION.md](VISION.md) for full spec.

---

## Production Infrastructure

### Current: Zero OpEx (Phase 2–3)

Architecture: Markdown in GitHub + Obsidian plugin (local-first)
- GitHub hosts public markdown repositories (free)
- Obsidian plugin provides schema validation and graph view locally
- NSM validator runs pre-commit (via git hooks or CI)
- No database required; no infrastructure to manage

Cost: $0–8/month (optional Obsidian Sync) | Ops: ~1 hour/month

**CI/CD — complete:** GitHub Actions workflow, `--format json` flag, `pip-audit`.

**CI/CD — remaining:**
- [ ] Pre-commit hook (husky / git hooks): run Pass 1–2 locally before commit; block commit on blocking violations
- [ ] GitLab CI template: equivalent workflow for GitLab-hosted universes

**Local authoring workflow (Claude Code integration):**
- [x] `PostToolUse` hook on `universes/**/*.md` writes: fires the validator automatically whenever a node file is edited or created mid-session; block and warn violations injected into the next turn's context; inform-level output suppressed to avoid noise; silent when the universe is valid — `.claude/hooks/validate_node.py` + `.claude/settings.json`
- [x] `status: draft` suppression: draft nodes skip Pass 2 outgoing reference checks and are excluded from Pass 3 semantic checks; active stories may reference draft scenes silently; stories containing draft scenes are deferred from Pass 3 per-story (not universe-wide) — enables cascade edits without validation noise during in-progress work
- [ ] **Context-scoped authoring support** `[next priority]`: bring only the relevant story or change-set subgraph into authoring context rather than the full universe; large universes (e.g., Curse of Strahd) are unwieldy to load in totality; the scope unit is the story or named change set; design must account for cascading world-state dependencies that cross story boundaries

The pre-commit hook and the `PostToolUse` hook cover different moments: the Claude hook gives live feedback during authoring; the pre-commit hook enforces repo integrity before commit. Both are needed.

**Public presence (before Phase 2 launch):**
- [ ] GitHub repository (public): permanent URL; working validator; forkable — publish after Piece 2 article
- [ ] Domain and landing page: minimum viable landing page before Phase 2 plugin submission

### Phase 4+: Minimal OpEx

When multi-user concurrent editing is needed, migrate to managed services.

| Tier | Service | Cost | When |
|---|---|---|---|
| Phase 4 start | Supabase free | $0 | Small teams |
| Phase 5 | Supabase Starter | $25/month | Growing teams |
| Phase 5+ | Supabase Pro + serverless backend | $125+/month | Enterprise |

Why Supabase over self-hosted Postgres: zero operational overhead, open source (not vendor lock-in), built-in auth/realtime/storage, free tier covers early teams, Postgres SQL is fully portable.

---

## Ecosystem Integrations

Story Complete produces the validated graph. Ecosystem integrations are the surfaces through which that graph connects to adjacent tooling — both as an exporter and as an importer from existing spec artifacts.

### Implementation Project Templates

Story Complete as a platform requires a standard entry point for downstream implementation projects. The convention: a `story-spec/` directory at the implementation project root holds the exported NSM context; `templates/CLAUDE.md` in this repository provides the Claude Code context file.

- [x] `templates/CLAUDE.md` — Claude Code context file for implementation projects; instructs Claude on graph literacy, node type semantics, connection meanings, task patterns, invariants, and the upstream reporting protocol; references `story-spec/context.md` by convention; no user-fillable placeholders
- [x] `docs/SETUP.md` — "Starting an Implementation Project" section documenting the `story-spec/` convention and export → template → re-export workflow
- [ ] `tools/init-impl-project.py` — scaffolding script: accepts `--universe <name>` and `--output <dir>`; runs `nsm-context export`, copies `templates/CLAUDE.md` to the output directory root, creates `story-spec/` with the exported context; one command from validated universe to ready implementation project

---

### OpenSpec `[priority]`

- [ ] `--slice openspec` flag: emit per-capability `spec.md` files in OpenSpec SHALL-statement format derived from `scene.expected_outcomes[]`; one `object.*.md` → one capability spec; makes Story Complete the validated source feeding OpenSpec-format downstream tooling
- [ ] OpenSpec import utility: parse OpenSpec `spec.md` SHALL-statement files and scaffold `object.` nodes with `expected_outcomes[]` derived from requirements; one capability → one object node + one draft scene per SHALL statement; output is draft nodes for author review, not auto-merged
- [ ] Story Complete + OpenSpec composition guide: "OpenSpec tells your AI what to change next; Story Complete tells your AI the full validated state of what exists." Target: teams already using spec-driven development who want satisfiability checking, coverage enforcement, and narrative completeness guarantees on top of their delta-based workflow; framing is composition, not competition

### Gherkin Bridge

- [ ] Gherkin import utility: parse `.feature` files and scaffold Story Complete scene nodes from Given/When/Then. `Given` → `preconditions`, `When` → `## The Interaction`, `Then` → `## Expected Outcomes`. Output is draft scenes for author review, not auto-merged nodes.
- [ ] Story Complete vs. BDD comparison guide: specific, honest comparison of Story Complete scenes against Gherkin scenarios; target: teams that tried Cucumber and found it brittle

### Graph Delta Analysis (`--diff` mode) `[priority]`

*Priority raised — directly addresses the brownfield change-communication gap; reviewer-facing diff output complements `--slice` outputs and closes Story Complete's clearest disadvantage relative to delta-first SDD tools.*

- [ ] Reachability regressions: stories reachable before the change and not after
- [ ] New contradictions introduced: `contradicts` edges that did not exist in the prior state
- [ ] Downstream confidence impact: scenes whose precondition chains pass through a modified scene
- [ ] Coverage regressions: objects or characters that had scene coverage before and do not after

---

## Roadmap Phases

### Phase 0 — Foundation `[complete]`

Story Complete system design and reference implementation for Career Compass. Schema v1.0: node type schema, connection type taxonomy, JSON front matter format, variable interpolation syntax, folder structure as ontology.

### Phase 0.5 — Schema v1.1 and Three Little Pigs POC `[complete]`

Multi-character support (`primary_character`, `secondary_characters`), `condition.` and `eval_result.` node types, `status: stub`, `tags`, `prominence`. Three Little Pigs universe. Deterministic regression test corpus spec (authoring completed in Phase 2).

### Phase 1 — Story Taxonomy and Readiness Framework `[complete]`

INVEST and SPIDR quality gates specified as Pass 3 extensions. Schema v1.2: `world_change[]`, `object.outcomes`, `milestone`, `scene_type`, `story_type`, `universe.` node type with assertion types, `universe.genre` and `nsm/meta.genre-profiles.yaml`, `story.decision_log`, `story.success_criteria`, `scene.expected_outcomes[].telemetry`. Chronological roadmap coherence spec. Schema v1.3: `scene.character_state`, `scene.character_state_after`, `story.emotional_arc`, `nsm/meta.emotion-vocabulary.yaml`.

### Phase 2 — Obsidian Plugin `[planned]`

See **UI Layer** for full checklist.

### Phase 3 — Validation Pipeline `[active]`

See **Phase 3** section above.

### Phase 4 — LLM Authoring Layer `[planned]`

Authoring prompts per node type, Pass 4 reasoning, story review generator, contradiction resolution assistant, Claude plugin, coding agent context export. Web CMS and demo sandbox — see **UI Layer**. See [VISION.md](VISION.md) for full module list.

---

### 4b. Authoring Change Set Model `[planned — Phase 4, load-bearing]`

**The problem:** Without a structured submission path, the authoring agent writes raw markdown node files directly. The JSON front matter is schema-constrained and easy to malform. The agent will produce Pass 1 failures routinely — broken references, missing required fields, invalid values. Every failure is a correction loop that erodes trust in the authoring layer and undermines the value proposition of Story Complete.

**The model — proposal → validate → write:**

The agent never writes a node file directly. Instead:

1. The MCP server returns a `scaffold_node` delegation prompt with the schema pre-loaded for the requested node type, the current world state (from `nsm_context.py`), and the set of satisfiable precondition sources available.
2. The agent fills in a **structured node proposal** — a JSON object matching the node's required and optional fields, with prose sections as keyed strings. No file format. No markdown. No JSON-in-a-code-block.
3. The MCP server receives the proposal, synthesises it into a correctly-formatted `.md` node file (JSON header + prose sections), and immediately runs Pass 1.
4. The Pass 1 result is returned to the agent before anything is written to disk. If it fails, the agent receives the specific field errors and retries the proposal. No broken files hit the universe.
5. On Pass 1 pass, the file is written. The agent can then call `validate_universe` to confirm Pass 2 and Pass 3 integrity.

**Why this is load-bearing:** The authoring layer only has value if the nodes it produces are valid. A Pass 1 failure rate above ~10% means agents spend more time correcting schema errors than authoring content. The proposal model makes the schema a constraint the tool enforces, not a guideline the agent must memorise.

**Node proposal format (draft):**

```json
{
  "node_type": "scene",
  "node_id": "scene.example-interaction",
  "fields": {
    "status": "draft",
    "primary_character": "character.user",
    "location": "location.authoring-environment",
    "object": "object.nsm-validator",
    "preconditions": [{ "source": "scene.prior", "outcome": "world-change-id" }],
    "world_change": [{ "id": "example-done", "description": "...", "outcome_type": "state_change" }]
  },
  "prose": {
    "setup": "...",
    "the_interaction": "...",
    "expected_outcomes": "...",
    "when_it_goes_wrong": "..."
  },
  "connections": {
    "follows_from": ["scene.prior"],
    "rules_in_effect": ["rule.determinism-boundary"]
  }
}
```

**What needs to be built:**
- [ ] Node proposal JSON schema — one schema per node type, derived from `nsm/meta.schema.yaml`; defines the exact fields and allowed values an agent must fill in; versioned alongside the meta schema
- [ ] `tools/scaffold.py` — accepts a node proposal JSON; validates required fields and allowed values (Pass 1 subset, no file I/O); synthesises the `.md` file (JSON header block + prose sections in correct order); writes to universe directory; returns Pass 1 result
- [ ] `scaffold_node` MCP tool (update) — full proposal → validate → write loop; replaces the delegation-prompt-only design; returns structured errors on Pass 1 failure so the agent can correct and resubmit without a human in the loop
- [ ] `propose_edit` MCP tool — accepts a partial update to an existing node (field patches + prose section replacements); reads the current file, merges the proposal, runs Pass 1 and Pass 2 reference check, writes on pass; supports iterative refinement without full node rewrites
- [ ] Regression fixture: `test.scaffold-valid-scene` — golden scaffold output for a minimal valid scene proposal; confirms the synthesiser produces schema-conformant output across schema versions

### Phase 5 — Community Plugin `[planned]`

See **UI Layer** for plugin spec. See [VISION.md](VISION.md) for full spec.

### Phase 6 — Execution Connectors `[planned]`

Jira story/scene/outcome sync, Gherkin export, bidirectional status. See [VISION.md](VISION.md) for full spec.
