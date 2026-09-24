# Story Complete — Roadmap

Active work and phase checklists. For closed principles and foundational decisions, see [PRINCIPLES.md](PRINCIPLES.md). For long-term strategy and domain expansion, see [VISION.md](VISION.md).

---

## Product Direction

Story Complete is a **validation service**. It does not provide an authoring tool — users already have one (Claude, Cursor, VS Code, plain markdown). The lowest-friction offer is an MCP server that validates what they are already authoring, in the tool they are already using, without requiring any behaviour change.

**The architecture:**
- Schema is open source — tells users what to author; the adoption channel
- Validator passes are server-side — the business logic; the moat
- MCP server is the only external interface — local (free) for development, hosted (paid) for teams and CI

**Deployment track (added 2026-07-10; tiers corrected 2026-07-21):** the near-term deployment context is an internal product & software engineering team (authoring surfaces: Claude Code and Claude Cowork), not a public SaaS launch. Validation runs at three tiers: **local** (PostToolUse hook + pre-commit hook + `validate.py --path` — nothing transmitted), **PR gate** (GitHub Action running the engine in-runner — no hosted dependency), and a **Cowork tier** whose shape is decided in Goal #17. The server-side moat architecture above is retained as the long-term SaaS direction but does not govern near-term sequencing. Whole-graph evaluation (Pass 2–3) is intrinsic; whole-graph *transmission* is an artifact of the SaaS topology only.

**Which tier enforces, and which only informs.** The local tier enforces *in Claude Code only*, because a PostToolUse hook runs whether the model elects to call it or not. The plugin format does declare hooks (`hooks/hooks.json`) and they are listed as a Cowork plugin component — **but they do not fire there**: the Cowork VM spawns the CLI with `--setting-sources user`, which excludes plugin scope, so plugin hooks are dropped during settings resolution (`anthropics/claude-code#27398`, closed as duplicate; see also `#63360`, `#47993`). Skills, commands and MCP servers from the same plugin load correctly. So a Cowork-side validator call is something the model *chooses* — persuasion, which [the Enforcement Principle](../CLAUDE.md) exists to reject. **The PR gate is therefore the enforcement tier for every Cowork-authored change**; the Cowork tier is fast feedback and nothing more. This is not a gap to close later: `action.yml` already runs in-runner, and a spec repo with branch protection is already enforced no matter which surface authored the change.

**And the failure mode is our own thesis, pointed at our own delivery mechanism.** The dropped hook is *silently* skipped — no error is logged. A team that ships a validation hook in its plugin would believe every Cowork edit was checked, and none would be. That is BR-G12 exactly ("a green run that validated nothing is worse than a red one, because the author believes they were checked"), arriving from outside the engine. Consequence for Goal #17: **do not ship a hook on the assumption it enforces.** If one ships at all, it ships with a positive check that it actually fired.

*Corrected 2026-07-21 — the transmission claim was wrong.* This paragraph previously called the Cowork connector "the sole tier that transmits universe content." In a **remote** Cowork session the connected folder is already processed on Anthropic's servers by Cowork itself, before Story Complete is involved at all; in a **local** session nothing leaves the device and a hosted connector is unnecessary. The privacy argument for avoiding a hosted tier is decisive only where the hosted tier is not needed, and moot where it is.

**Retired:**
- Obsidian Plugin — users have authoring tools; building another one is the wrong bet
- Web CMS — same reason
- Community Plugin — same reason
- Pre-commit hook — *SaaS track only* (ships validator logic to the user's machine; conflicts with the server-side moat). Reinstated on the internal track, where the moat constraint does not apply — see Goal #15
- Authoring Change Set Model — scaffold.py and the proposal loop are the user's harness's responsibility, not Story Complete's

---

## Open Decision: Mandate Pydantic

*Added 2026-08-09.* Proposal: mandate Pydantic for schema/data validation in this project (likely candidates: node parsing in `nsm/validate.py` and the `_pass*.py` modules, or the `meta.schema.yaml` field contract itself).

This conflicts with a constraint stated elsewhere in this file and in `CLAUDE.md`: the validator is **stdlib + PyYAML only** — no other dependencies (see Goal #15's "no Docker; Pass 1–3 is stdlib + PyYAML" and Goal #16 candidate #2, where adding `z3-solver` is flagged as a trade needing an explicit decision precisely because it costs this property). Adopting Pydantic is the same category of trade, not a style preference — it is a real dependency added to code that currently has none.

- [ ] Decide: does Pydantic replace the current hand-rolled dict/YAML validation in the node-loading path, or is its use scoped narrower (e.g. only new tooling, not the Pass 1–3 core)? Resolve the stdlib-only conflict explicitly — amend or retire that constraint, or scope Pydantic's mandate to exclude the parts of the codebase it protects.

---

## Open Decision: Assess Schema.org and RDF Schema (RDFS)

*Added 2026-08-09.* Assess two prior-art vocabularies as positioning/framing reference — explicitly to sharpen the contrast against Chronium's offerings (see Goal #4), per Goal #16's "shop window" positioning concern and the same landscape-research pattern that already covers SHACL, Pact, and Palantir's Ontology.

- **[Schema.org](https://schema.org/)** — a shared, flat vocabulary of types (`Person`, `Event`, `Product`, …) and properties for structured data, consumed by search engines. No preconditions, no world-state transitions, no satisfiability checking — it describes *what things are*, not *what must be true before a scene can occur*. Useful as the "everyone already knows this shape" baseline to contrast against NSM's graph-of-typed-claims model.
- **[RDF Schema (RDFS)](https://en.wikipedia.org/wiki/RDF_Schema)** — W3C vocabulary for RDF: classes (`rdfs:Class`), property hierarchies (`rdfs:subClassOf`, `rdfs:subPropertyOf`), and type constraints on triples (`rdfs:domain`, `rdfs:range`). Closer kin than Schema.org — both are typed-graph systems — but RDFS/OWL model taxonomic and relational consistency (is this triple well-typed?), not narrative satisfiability (can this precondition be produced by an earlier world_change?). The gap between "well-typed graph" and "satisfiable path through the graph" is the same distinction Goal #16 draws against SHACL and the neurosymbolic literature.

- [ ] Write up the comparison (where does each stop short of NSM's satisfiability/coverage checking) and fold the result into the positioning material Goal #16 already flags as needed (§6 item 3: "the three-sentence position and the prepared UML answer")
- [ ] Decide whether this belongs in `docs/research/` as its own landscape note (matching the Goal #14/#16 precedent) or as a subsection of the existing `context-substrate-landscape.md`

---

## Phase Status

| Phase | Name | Status |
|---|---|---|
| 0 | Foundation | ✅ Complete |
| 0.5 | Schema v1.1 + Three Pigs POC | ✅ Complete |
| 1 | Story Taxonomy + Readiness Framework | ✅ Complete |
| 3 | Validation Pipeline | ✅ Complete |
| 4 | Hosted Validation Service | Shelved 2026-07-22 — hosted transport removed |
| 5 | Continuity | Planned |
| 6 | Execution Connectors | Planned |

---

## Active Priority Stack

*Resequenced 2026-07-10 for the internal-team deployment track; resequenced again 2026-07-21 to put the Cowork authoring surface ahead of both the pilot and Continuity. Resequenced again 2026-08-29 to put bug-hunt remediation ahead of all three — the sweep found gate-integrity defects in surfaces that are already shipped and in use, and onboarding a team onto a gate with a known hole is the one sequencing mistake that is expensive to undo. Decision dependencies — top to bottom.*

| Priority | Item | Type | Dependency |
|---|---|---|---|
| ~~1~~ | ~~Authoring instructions: spec-repo kit + generated authoring guide (Goal #15)~~ | — | ✅ Complete 2026-07-11 |
| ~~2~~ | ~~Engine packaging + hook templates (Goal #15)~~ | — | ✅ Complete 2026-07-11 — engine installs from a pinned tag; `nsm-validate` / `nsm-context` / `nsm-serialize` |
| ~~3~~ | ~~GitHub Action merge gate — in-runner (Goal #10, internal variant)~~ | — | ✅ Complete 2026-07-11 — `action.yml` composite action; wheel published per release; branch protection makes the check required |
| ~~4~~ | ~~Drift-detection minimum (Goal #13, first item)~~ | — | ✅ Complete 2026-07-11 — gate specs and gate code share one rule identity; divergence fails CI (BR-G11) |
| ~~5~~ | ~~Ratification — Story Complete as the single signer (Goal #15)~~ | — | ✅ Complete 2026-07-17 — `ratified: { by, on, sha }` (schema v1.12), `nsm-ratify` / `--unsign`, BR-S19 ACTIVE, coverage inform; canonicalization fixed in `nsm/_canonical.py`. Chronium migration remains (Goal #15) |
| **6** | Bug-hunt remediation — Critical + High cluster (Goal #19) | **Build** | Added 2026-08-29. BUG-A02, A03 and A05 fixed 2026-09-24 (see CHANGELOG); A01, A04 and A06 ruled the same day and ready to build. Remaining in shipped, in-use surfaces: Continuity claims `pass` over outcomes it never judged (BUG-A01 — its known cause, A02, is fixed; the reporting hole is not), an empty `resolution_note` clears a Rule #4 merge block (BUG-A04), and a scene with null character/location/object validates clean (BUG-A06). Ahead of #7 because A01 is in the conformance report #9 depends on. Plan: [`plans/bug-hunt-remediation-2026-08-28.md`](plans/bug-hunt-remediation-2026-08-28.md). No ⚑ ruling outstanding in this cluster; BUG-A14 is parked with ratification (disabled 2026-09-24) |
| **7** | Cowork authoring surface (Goal #17) | **Decide** | Promoted 2026-07-21; **build side ✅ Complete the same day** — the plugin exists, is built from its sources, and is gated in CI. What remains needs a live Cowork session (prototype Option A; test whether a remote sandbox can install the wheel with no network), a licence decision before publication, and the session-mode fact-find the pilot org answers. No remaining item is blocked on code |
| **8** | Pilot universe + team onboarding (Goal #15) | **Author** | Build side unblocked; now also depends on #7, since Cowork is the PM authoring surface the pilot assumes. **Gated on the prior-inventions exclusion** (Goal #15 governance prerequisite) — the license now permits company use; the IP-ownership question does not |
| **9** | Test Continuity validator + closed-loop regeneration (Goals #9 + #14) | **Build** | The enforcement mechanism — resequenced up from Phase 5 per Goal #14; needs #8 for a live target. **Blocked on #6** — BUG-A01 means the report can still say `pass` over outcomes it never judged. The extractor no longer drops class-based results (A02, fixed 2026-09-24), but a result lost any other way would still read as clean until A01 lands. Slices 1–4 shipped; the self-model is tagged (13/24 scenes) but Layer 3 has not run against it yet — blocked on the outcome-verifiability decision, not on code. Layer 4 is deferred indefinitely (2026-07-21). Inherits the fingerprint from #5 rather than defining a second one. Named per [ADR 0007](decisions/0007-continuity-not-marionette.md) |

*Removed from the stack (2026-07-10):* Product Pass ROI gate (Goal #12 — dissolved under company procurement), Universe Management Portal (Goal #11 — deferred; a key-issuance script suffices for one team), public presence (deferred — no external users on this track).

---

## Repository Health

*Constant priority — reviewed on every PR cycle, not deferred to a scheduled pass.*

**This quarter:**
- [ ] Positioning per [`research/modelling-standards-map.md`](research/modelling-standards-map.md) § 6 item 3 — the three-sentence position and the prepared UML answer into `docs/README.md` and `docs/SALES-FUNNEL.md`, so there is one prepared answer rather than an improvised one per conversation. (The vocabulary half is done: `borrowed_vocabulary` in the canonical glossary, and Rules #3/#6 restated as Design by Contract in CLAUDE.md)
- [ ] The canonical glossary is authoritative by convention only — nothing in `nsm/` parses it, so a term can drift out of the prose without any signal. A Pass 3 prose-vocabulary check would close it. Sizeable work; noted here so the gap is not mistaken for enforcement that exists
- [ ] **No universe in the corpus contains a single stub node** (found 2026-07-21). The item that used to sit here asked for five `curse-of-strahd` stub objects to be promoted; two are now `active` and the other three no longer exist as files, so the item was obsolete in both directions. The consequence is bigger than the stale item: every engine behaviour that depends on `status: stub` — Pass 3 skipping stubs, the stub-node gap list, stub scenes in active stories — is exercised only by synthetic fixtures, never by a reference universe. Decide whether one universe should carry stubs deliberately, as the corpus's worked example of an unfinished graph
- [ ] `templates/spec-repo/pre-commit` uses `realpath --relative-to`, which is GNU coreutils. Works in Git Bash and on Linux CI; a colleague on macOS with BSD `realpath` would hit it. Not a problem for a solo Windows author; it is one at the pilot. **Severity corrected 2026-08-29 (BUG-A17, Goal #19):** the consequence is not that a macOS colleague is inconvenienced — the `|| echo "universes"` fallback substitutes a guessed prefix, so in a repo declaring its own `universes_root` the hook matches no staged path and **exits 0 having validated nothing**. That is the same silent-green failure BR-G12 exists to prevent, and it is a pilot blocker rather than a papercut. Tracked with its repro in Goal #19
- [ ] `universes/career-compass` — four stories now warn on `propp.acquisition-outcome-required`: `story.applying-to-a-match`, `story.career-path-exploration`, `story.skills-gap-exploration`, `story.return-visit-job-search`. Each is a `core-journey` that produces no `outcome_type: signal` outcome — it delivers nothing the character can act on. The finding was always true and was unreachable until v0.3.0, because the stories carried unregistered `story_type` values (`transactional`, `exploratory`, `return-visit`) and `_pass3_propp` silently skips a type it cannot resolve. Two candidate resolutions, and the choice is the authoring decision: author the missing signal outcomes, or conclude these are not core journeys and that the taxonomy needs a type for a secondary value path (the remap to `core-journey` was the closest honest fit among registered types, not a comfortable one)
- [ ] **Strategy-doc contradiction (found 2026-07-18):** `PRINCIPLES.md` § Foundational Decisions #5 still states, as a closed decision, "Distribution strategy: Obsidian plugin + Claude plugin → standalone → execution connectors," and `VISION.md` spends its Phase 5 Strategy Pivot section, its Obsidian + Juggl → Cytoscape.js visualization plan, and its Knowledge-Workers/Product-Leaders go-to-market channels designing an Obsidian plugin and a Web CMS in detail. This file's own Product Direction section retired both ("users have authoring tools; building another one is the wrong bet"). The three docs disagree; needs an explicit decision (confirm the retirement and correct PRINCIPLES.md + VISION.md, or reverse the retirement here) rather than a silent read-around
- [ ] **Two reasoning modules are committed to in prose but never registered, not even as `planned`, in `nsm/meta.reasoning-modules.yaml`:** `module.emotional-arc-review` (`PRINCIPLES.md` § Story Spine and Emotional Arc commits to this validating the `character_state`/`character_state_after`/`story.emotional_arc` fields already shipped in schema v1.3) and `module.edge-inference` (`VISION.md` Phase 4 — AI-inferred edge proposals; the natural building block for Goal #16 candidate #1, universe ingest). Register both as `planned` with an input/output contract, or explicitly drop the commitment from the docs that make it

**Deferred:**
- Arc node type (`arc.` prefix, `arcs/` folder) is in the schema and naming convention table but unused — deferred to Phase 5; natural introduction point is Continuity arc-level conformance checking
- `tools/serialize.py` — at ~375 lines; no further split needed until next extension

---

## Near-Term Goals

*Goals are numbered as stable identifiers, not priority ranks. Current sequencing is in the Active Priority Stack above. Goals 9, 13, 14, and 15 carry the immediate internal-track work; Goal 10 is conditional on the Cowork connector decision; all others are subsequent.*

### 0. Repository & Codebase Health ✅ Closed

All 13 findings from the 2026-05-28 health check resolved same day. Next health check due before Phase 4 launch (see Goal #13).

---

### 1. Naming and Brand Architecture ✅ DECIDED

Product = **Story Complete** (only public name); methodology = **NSM** (internal IP); schema open source, validator server-side. Open: the five claim-staking articles (Flat Backlog Problem; What a Story Complete model is; Integrity Testing for Products; The Cost of an Incomplete Story is a Cliffhanger; Story Complete as AI Contract) → LinkedIn + Substack, anchored by the tagline, driving readers to the repo. *(Corrected 2026-07-18: Piece 5, "The Cost of an Incomplete Story is a Cliffhanger" — VISION.md § The Writing Plan — was missing from this list.)*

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

### 3. Scale and Genre Testing Program ✅ Universes shipped

All seven planned reference universes exist (three-pigs, career-compass, plausible, curse-of-strahd, requirements-conflict, issue-triage, curriculum-unit), covering every registered genre. Remaining claim to validate explicitly — runtime by scale tier: Micro (≤8 scenes) <1s · Small (8–20) <5s · Medium (20–50) <30s · Large (50+) arc grouping required; runtime is a design constraint.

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

The canonical Chronium universe lives in the Chronium product repo (`chronium/universe/chronium/`, 200+ nodes) and is validated there via `--path` (BR-G12) — the first private, large-scale product-spec universe. Remediation of its validation findings is tracked in Chronium's own ROADMAP. The `.untracked/chronium/` copy here is a stale pre-rebrand draft, archived.

- [ ] Phase 3 — Full Scene Coverage (planned)

---

### 5. Scene Type Coverage Role ✅ Complete (2026-07-10, schema v1.10) — see [CHANGELOG.md](CHANGELOG.md)

---

### 6. Governance Definition of Done

> **A new contributor can follow any precondition chain, identify its satisfying world_change, and understand the character's state at each scene without asking a human.**

This is testable. After any new universe is published, select a scene a first-time reader might arrive at without prior context. Verify that all referenced nodes, character states, and precondition sources are resolvable within two connection hops using only the node files.

---

### 7. Narrative Integrity Framework ✅ Complete — Greimas/Propp/Dramatica/Genette Pass 3 rules; see [CHANGELOG.md](CHANGELOG.md)

---

### 8. SDD Ecosystem Positioning ✅ DECIDED

Story Complete is the validation layer that makes SDD guarantees computable — semantic graph integrity (satisfiability, reachability, coverage, narrative rules) that delta-first tools do not provide. OpenSpec composes (change-proposal layer), it does not compete. Feature test: does it make graph integrity more computable? Build. Does it duplicate a delta-first tool? Validate instead.

---

### 9. Continuity — The Spec-Driven Validation Triad

**Resequenced (2026-07-10):** the Test Continuity arm is promoted to the Active Priority Stack (Priority 7) as the enforcement mechanism, per Goal #14's argument that conformance checking is existential rather than a paid-tier feature. It ships with closed-loop regeneration (violation → precise next instruction). The Architecture and UI arms remain Phase 5.

**Reshaped (2026-07-17) — the ledger before the matcher.** Goal #9 was written matcher-first (the strict Layer 0–3 test↔outcome matcher as the headline). The adoption analysis inverted that: each capability must pay for itself before the next is built, so Priority 7 ships in slices, and the strict matcher is **last and probe-gated**. The order a user meets it: (1) EXTRAPOLATE — a deterministic export of what must be tested and observed per scene; (2) LEDGER — is the universe implemented at all, per scene, honestly degraded (a spec edit flips a claim to *conformance unknown*, never silently green); (3) ROADMAP VIEW — how a new capability fits incrementally (`--diff` graph delta + node lifecycle). The strict Layer 0–3 matcher and closed-loop regeneration come only if a mappability probe (≥ ~70% of a 15-scene sample's outcomes deterministically assertable) says build them. *(That last sentence is what was decided on 2026-07-17. It is no longer true — the matcher shipped in slice 3 without the probe; see the correction under the slice list.)* The slices:
1. **Structured outcome format** — ✅ shipped (schema v1.13; see below and CHANGELOG).
2. **Requirements export** — per-scene deterministic view: required tests (setup chain, assertion targets by outcome ID, adversarial cases, NFR checks, threshold) + required observability signals (telemetry bindings). Scopes the telemetry pass to the universe that owns the instrumentation registry.
3. **The ledger** — eval-writer (runner adapter = the pilot's stack; fired by a runner hook), `eval_result` write-back through `_node_write`, BR-CT6 staleness via `outcome_block_hash` (re-scoped onto `expected_outcomes[]` first — see slice-1 note), implementation-coverage inform. First Chronium run is BASELINE mode: report, block nothing.
4. **Self-model conformance** — ✅ tagging shipped (2026-07-21); the checker has met a real test suite. Layer 3 still blocked — see *What needs to be built* below.
5. **The roadmap view** — `--diff` (reachability regressions, new contradictions, downstream confidence, coverage regressions) + a per-node lifecycle report (stub → draft → active → ratified → verified).
6. **Chronium end-to-end** — export consumed by its harness, ledger populated from real test runs, delta exercised on a real change; findings filed upstream as engine gaps.

**The numbering above was corrected on 2026-07-21, and two plan items were resolved rather than carried.** This list and the Test Continuity checklist below had drifted into naming different work "slice 4", which meant the plan could not say what came next.

*What actually happened to the probe.* The strict Layer 0–3 matcher was written here as a **conditional** slice, gated on a mappability probe (≥ ~70% of a 15-scene sample's outcomes deterministically assertable). Slice 3 shipped the matcher, the violation contract and `--format agent` anyway, and the probe never ran — so the gate was bypassed by building the thing it was meant to gate. A gate cannot be applied retroactively to a decision already made, so **it is retired as a gate**. What it was measuring is still worth knowing, and slice 4 now produces that number as a by-product: tagging a real suite *is* the measurement of how many outcomes are deterministically assertable.

*Layer 4 is deferred indefinitely — decided 2026-07-21.* It would have asked whether a covering test *meaningfully* exercises its outcome or asserts emptily. That is a judgement about the competence of the team downstream, and they have their own AI-assisted process for it. **Story Complete says whether the spec is covered, not whether the covering work is any good** — the same boundary that retired Goal #5, applied to quality instead of generation. `module.test-adequacy` will not be registered. BR-CT7 stays GAP deliberately: it is the standing guard that *if* a semantic layer ever ships, its findings can never block, and `continuity_check.py` already reports `semantic_layer: not-run` so the layer's absence is stated rather than inferred.

**The thesis:** The Story Complete universe is the single source of truth for what an implementation must do, how it must be structured, and how it must be experienced. Continuity is the name for the three conformance validators that check generated artifacts against that source of truth. AI harnesses generate; Continuity checks. The spec is the script the implementation is checked against.

**Three arms. One graph.**

| Arm | Validates | Primary graph material |
|---|---|---|
| **Test Continuity** | Does the test suite cover what the spec declares? | `scene.expected_outcomes`, `pass_threshold`, `rules_in_effect`, `world_change[].sets`, `contrasts_with` |
| **Architecture Continuity** | Does the service structure match the object graph? | `object.depends_on`, `object.outcomes`, `rule.assertion`, `follows_from` chains |
| **Experience Continuity** | Does the UI surface what the spec declares observable? | `object.exposes`, `character_state`, `location.spine_function`, `scene.expected_outcomes` |

**The layer taxonomy (all arms):** the five-layer sequence (deterministic Layers 0–3, delegated warn-only Layer 4) is defined in `docs/ARCHITECTURE.md` § continuity layer taxonomy and catalogued as BR-CT1…BR-CT7. Self-model spec: `object.test-continuity`, `story.continuity-conformance`. BR-CT6 consumes `nsm/_canonical.py::outcome_block_hash` — the fingerprint already exists (ADR 0006).

#### Test Continuity

**Critical-path dependency — ✅ shipped (slice 1, schema v1.13):** the structured outcome format. Every outcome carries a stable ID `{scene-id}/o{n}` in `scene.expected_outcomes[]`, enforced well-formed and unique by BR-S20, mechanically backfilled across the reference universes (`tools/backfill_outcome_ids.py`). This was the dependency the entire enforcement claim rests on — without stable IDs, test↔outcome matching is inherently semantic and Layer 3 collapses into Layer 4. See CHANGELOG. Everything below is the consumer (slices 2–6).

**Shipped — slices 1–3 (see CHANGELOG).** The structured outcome format and stable
outcome IDs (schema v1.13, BR-S20); generation mode `tools/continuity_plan.py` gated to
the `product-spec` genre; the manifest format and its pytest reference extractor
(BR-CT1); `tools/continuity_check.py` running Layers 0–3 (BR-CT2, CT3, CT4, CT5, CT8)
with the machine-readable violation contract and `--format agent`; and the write-back
`tools/eval_writer.py` with staleness (BR-CT6) and enforced immutability (BR-S21,
schema v1.16). BR-CT1…BR-CT6 and BR-CT8 are ACTIVE.

**What needs to be built:**
**Slice 4 — self-model conformance: tagging ✅ done 2026-07-21.** Coverage went
**2/24 scenes and 5/100 outcomes → 13/24 and 44/100**; three untested tools
(`serialize.py`, `nsm_context.py export`, Pass 4) got their first tests, which found that
`--format jsonl` had never once succeeded. See [CHANGELOG.md](CHANGELOG.md). **Layer 3 has
still not executed against the self-model** — BR-CT2 blocks while any active scene lacks a
covering test, and the eleven that remain are the subject of the item below.

- [ ] **Decide what to do about the outcomes no test suite can assert** — the full
  analysis is [docs/plans/human-outcomes-decision-memo.md](plans/human-outcomes-decision-memo.md),
  which proposes and decides nothing. Read outcome by outcome rather than scene by scene,
  the eleven uncovered scenes are **four problems**: outcomes whose evidence exists but is
  claimed by another scene (a modelling defect — two scenes declaring the same outcomes);
  human outcomes with a machine-checkable proxy (re-author against the artifact, which is
  a better spec anyway); outcomes asserting a *harness's* output rather than this
  product's (the boundary that deferred Layer 4); and four genuinely unverifiable
  judgements. Only the last needs a schema affordance, and it belongs on the **outcome**,
  not the scene — every scene involved is mixed, so a scene-level flag would exempt
  checkable outcomes silently, which is the failure BR-G12 exists to prevent. The memo
  sequences the schema change **last** on purpose: shipped first it is the cheapest way to
  clear every finding in it
- [ ] **`required_narrative_sections` is declared by the schema and enforced by nothing**
  (found 2026-07-21, while documenting it in the generated guide). The schema names a prose
  skeleton for seven node types; no pass reads the field, and a node carrying none of its
  sections validates clean. The guide now says so, which closes the documentation half — but
  a schema declaration no check honours is a dead contract, and the drift it permits is
  already measurable: **71 of 354 nodes (20%) across the reference universes are missing at
  least one required section**, concentrated entirely in the two oldest universes
  (career-compass 21/35, curse-of-strahd 44/195; curriculum-unit, issue-triage, plausible and
  requirements-conflict are at 100%). The split is the finding — recent authoring follows the
  convention unprompted, so this is old drift, not a live authoring failure, and the backfill
  is bounded.
  **Decided 2026-07-21: trim first, then warn.** Step 1 ✅ **done 2026-07-21** (schema v1.17):
  seven headings cut — `## Connections` from all six types declaring it, `## World Change`
  from scene. Both re-render structured header data; of 328 `## Connections` sections the
  dominant body is literally variable injection reading the block back out. Drift fell from
  71/354 (20%) to **52/354 (15%)** with no node edited, and career-compass from 21 to 5.
  Kept after testing the same argument against each: `## What It Depends On`,
  `## How It Is Reached`, `## How It Is Broken` (those fields carry IDs only — the prose
  carries why), `## Expected Outcomes` (complete and 93% migrated, but still optional and
  Rule #2 makes it the assertion list — revisit when the field becomes required), and all
  four eval_result sections (generated by `tools/eval_writer.py`, asserted by its own test).
- [ ] **Step 2 — warn on the sections that survive.** New Pass 1 check at **warn severity,
  never block**: these carry prose a human writes, and blocking a commit on a missing heading
  is the wrong trade for content nobody can auto-generate. Needs a BR ID and a fixture. The
  52 remaining gaps are now **real thin content, not bookkeeping** — 44 of them in
  curse-of-strahd, mostly stories missing `## The Journey` and scenes missing
  `## When It Goes Wrong`. That is the check earning its keep rather than nagging.
  `tests/test_authoring_guide.py::test_guide_does_not_claim_prose_sections_are_enforced` is
  the tripwire: it fails the day this lands, which is the reminder to re-render the guide
  from "not enforced by any pass" to whatever is then true
- [ ] `pass_threshold` semantics clarification — for deterministically evaluated scenes
  the threshold must be 1.0 (sub-1.0 legitimizes flakiness); sub-1.0 thresholds are
  meaningful only for stochastic/LLM-backed features. Schema description change
  (protected file; follows the schema-change checklist)
- [ ] **Production telemetry integration** — `VISION.md` § The Graph as Multi-Purpose
  Contract names a "Production Health Contract": `eval_result.pass_rate` propagating
  confidence backward through the `follows_from` graph, closing the loop between a
  declared `telemetry` binding on an `expected_outcome` and the live production signal
  it claims to prove. Named in VISION and in the World Anvil Opportunity Map; not
  scheduled as a slice here. Natural fit is a Test Continuity slice after the roadmap
  view (slice 5), since it needs the same `eval_result` write-back path BR-CT6 already
  established

#### Architecture Continuity

**What needs to be built:**
- [ ] Architecture manifest format spec — structured description of services, dependencies, and event contracts; each service entry maps to an `object.*` node ID
- [ ] Layer 0 extraction spec — the manifest is derived from the implementation by deterministic static analysis (import graph, service registry, event contract definitions), not accepted as an AI-generated self-description; a manifest that conforms to the spec proves nothing about the code unless it is mechanically derived from the code (BR-CT1)
- [ ] `tools/architecture-continuity.py` — reads serialized universe graph + extracted architecture manifest; checks service boundaries, dependency direction, event contracts, NFR satisfaction
- [ ] `module.architecture-conformance` — reasoning module for semantic scope checks (Layer 4, warn-only)
- [ ] `--slice architecture` enhancement on `serialize.py` — ensure architecture slice emits all fields needed by the validator

#### Experience Continuity

**What needs to be built:**
- [ ] UI design manifest format spec — structured description of what each screen exposes, how it navigates, and what error states it handles; each screen maps to a `scene.*` or `location.*` node ID
- [ ] Layer 0 extraction spec — the manifest is derived from the implementation by deterministic extraction (route table, component tree, error boundary registry) where the UI stack permits; where it does not, the manifest is flagged as described-not-observed and the report says so (BR-CT1, degraded mode)
- [ ] `tools/experience-continuity.py` — reads serialized universe graph + extracted UI manifest; checks observability, navigation, error coverage, outcome completeness
- [ ] `module.ui-conformance` — reasoning module for emotional tone alignment and micro-copy appropriateness (Layer 4, warn-only — this arm is the most Layer 4-heavy by nature, which is precisely why its semantic findings must never block)
- [ ] `--slice ui` enhancement on `serialize.py` — ensure UI slice emits all fields needed by the validator

---

### 10. Hosted Platform API and MCP Server `[conditional — Phase 4]`

**Internal-track variant (2026-07-10; corrected 2026-07-21):** CI validation runs **in-runner** via the GitHub Action — the Action checks out the spec repo, installs the engine at a pinned tag, and runs `validate.py --path` with no API key and no network dependency. The hosted MCP endpoint is required only as the Claude Cowork connector, and only in the narrow case that Goal #17's fact-find lands on: a team using **remote** Cowork sessions with local MCP disabled. The Supabase and Fly.io provisioning items below are **conditional on that outcome and must not be provisioned before it** — a paid service bought against an unanswered question. The hosted-Action distribution model described below remains the SaaS-track design, unchanged.

*The 2026-07-10 note framed this as "hosted MCP vs sandbox-local (Cowork clones the spec repo and runs the validator directly)". That was a false binary resting on a stale model of Cowork — it missed the local-MCP-on-host option entirely, and assumed a sandbox that can reach the network to install an engine. The real option space and the fact that decides it are in Goal #17.*

**Architecture direction:** Story Complete is hosted. The platform exposes two interfaces: a REST API for programmatic access and an MCP server for AI agents. Both are authenticated by API key. Validation logic stays server-side.

**Design principle — prompt delegation:** Story Complete never calls an LLM. When a tool response requires LLM reasoning (Pass 4, contradiction resolution, INVEST/SPIDR narrative feedback), the MCP server returns a structured delegation prompt alongside the deterministic output. The calling agent executes that prompt locally using its own model and its own tokens. Story Complete supplies the guardrails; the agent supplies the intelligence.

**Undecided — hosted SaaS chat (found 2026-07-18):** `VISION.md` § Authoring Surface describes a second authoring entry point alongside the MCP server: a hosted conversational chat surface, powered by the Claude API and billed by Story Complete, for users without Claude Desktop/Code. It has its own conversion funnel (§ Try-Before-You-Buy) and its own go-to-market channel (§ 3. Product Leaders). Nothing below tracks building it, and the internal-deployment pivot (Goal #15) makes Claude Code / Cowork the only authoring surfaces in scope for the near term — worth an explicit decision on whether this is shelved for the SaaS track or dropped outright, rather than left to lapse silently.

**Two tiers, one server:**

| Tier | Auth | Capabilities | Cost model |
|---|---|---|---|
| **Local / Open Source** | None | Validate (Pass 1–3), serialize, export context — runs against local files | $0, self-hosted |
| **Hosted / API** | API key | Same + Pass 4 reasoning, continuity reports, hosted universe storage | Free tier / Pro / per-call API |

**MCP tools inventory:**

| MCP Tool | Response type | CLI equivalent | Tier |
|---|---|---|---|
| `validate_universe` | Deterministic errors + optional delegation prompt | `nsm/validate.py` | Free / Hosted |
| `serialize_universe` | Deterministic graph JSON | `tools/serialize.py --slice <slice>` | Free / Hosted |
| `export_context` | Deterministic context package | `tools/nsm_context.py export` | Free / Hosted |
| `get_schema` | Schema content | `nsm/meta.schema.yaml` contents | Free |
| `continuity_test_suite` | Conformance report | `tools/test-continuity.py` | API key required |
| `continuity_architecture` | Conformance report | `tools/architecture-continuity.py` | API key required |
| `continuity_ui` | Conformance report | `tools/experience-continuity.py` | API key required |
| `scaffold_node` | Proposal → validate → write loop | `tools/scaffold.py` (Phase 5) | Free |
| `propose_edit` | Partial node update; merges patches, runs Pass 1+2, writes on pass | `tools/scaffold.py` (Phase 5) | Free |
| `resolve_contradiction` | Graph analysis + delegation prompt | (Phase 5) | Free |
| `review_story` | Graph analysis + delegation prompt (INVEST/SPIDR feedback) | (Phase 5) | Free |

**The tier gate is a single rule: any server-side token consumption is a paid feature.**

**What needs to be built (Phase 3 — local MCP server):** ✅ Complete

**The hosted transport was removed on 2026-07-22 — see [CHANGELOG.md](CHANGELOG.md).** Supabase is not the auth backend and no service is provisioned, so the code that assumed one is gone rather than dormant: `tools/auth.py`, the API-key middleware, `Dockerfile`, `fly.toml`, and the Supabase schema reference. `nsm-mcp` serves stdio and refuses any network transport. The deploy-pipeline, key-issuance, and usage-metering items that hung off those services went with them; the design content below stands, because what a hosted tier would look like is still an open product question and the answer was never the middleware.

Anything hosted starts from a new auth decision. Until then the two shipped distribution surfaces are the local MCP server (stdio) and the in-runner GitHub Action (`action.yml`), which needs no key and transmits no universe content.

**Universe ownership model:**

| Model | How it works | Phase |
|---|---|---|
| **Stateless** | Agent/Action sends all universe files as `universe_content` per call; nothing stored server-side | Phase 4 |
| **Stateful + incremental** | Universe stored server-side (keyed by commit SHA); diff computed against baseline; only changed nodes re-evaluated for Pass 1; Pass 2–3 always runs on full graph | Phase 5+ |

**On incremental validation:** Pass 1 is per-node; Pass 2–3 are whole-graph, so true incremental needs the Phase 5 stored-baseline model. In Phase 4 the full universe ships per call (~300KB for the largest universe — trivial). A Phase 5 optimization, not a Phase 4 blocker.

---

### 11. Universe Management Portal `[deferred — internal track needs only a key-issuance script]`

A web dashboard for managing the hosted validation service. Not an authoring tool — users continue to write nodes in their existing tools. The portal is the administrative surface for everything the MCP server produces.

**What it covers:**
- API key issuance and management (create, label, revoke, view last-used)
- Usage dashboard: calls per tool per month, quota remaining, tier status
- Validation history: past `validate_universe` runs with pass/fail and issue lists
- continuity report browser: stored conformance reports per universe, per run
- Universe registry: named universe identifiers for MCP calls (stateful model, Phase 5+)

**Technology:** Supabase auth + data; lightweight frontend (Next.js or plain HTML + Supabase JS client). No custom backend — the portal talks directly to Supabase via the client SDK; key issuance and usage writes go through Supabase RLS and server-side functions.

**What needs to be built:**
- [ ] Auth flow: Supabase email/password + magic link
- [ ] API key management UI: issue key (name + tier), copy plaintext once, list active keys, revoke
- [ ] Usage dashboard: calls this month vs quota, per-tool breakdown, last-used timestamps
- [ ] Validation history table: universe id, timestamp, overall result, issue count — links to full report
- [ ] Hosted deployment: Vercel (static); Supabase project URL and anon key via environment variables

---

### 12. Product Pass — ROI Analysis ✅ Dissolved (2026-07-10)

Company procurement replaced the personal-subscription calculus. The per-tool milestone analysis is preserved in git history (this file, pre-2026-07-17).

---

### 13. Internal Drift Management Strategy `[first item promoted to Priority 5 — 2026-07-10; remainder pre-scale gate]`

The taxonomy incident (Goal 5) is a proof case: a schema change in one file left three other files inconsistent for weeks with no automated detection. The four authoritative layers of the framework are:

1. **Schema** — `nsm/meta.*.yaml` (the contract)
2. **Validator code** — `nsm/_pass3_*.py` (the enforcement)
3. **Documentation** — `docs/` (the communication)
4. **Reference universes** — `universes/career-compass/`, `universes/three-pigs/` (the proof)

These four layers must be in sync at all times. Today there is no mechanism to detect or prevent drift between them. This is acceptable while there is one author and zero external users. It is not acceptable once users exist — silent failures and misleading validator output are trust-destroying.

**What needs to be designed and built:**

**Drift detection tests** ✅ Complete (2026-07-11) — gate specs and gate code share one rule identity; `tests/test_gate_drift.py` fails on any divergence (BR-G11). The check registries (`PASS1_CHECKS`/`PASS3_CHECKS`, `tests/test_check_registry.py`) extend the same property to pass wiring. See [CHANGELOG.md](CHANGELOG.md).

- [ ] **Schema change checklist in `docs/CONTRIBUTING.md`** — every file that must be reviewed on any schema field addition, taxonomy change, or validator pass addition; the checklist is checked off in the PR description before merge
- [ ] **Reference universe coverage contract** — formal declaration (as a Pass 4 fixture) that career-compass and three-pigs must exercise every INVEST and SPIDR check, both pass and fail paths; gaps in coverage are fixture failures
- [ ] **Changelog cross-referencing convention** — schema changelog entries in `meta.schema.yaml` must name the validator files, meta-gate files, and doc sections they affect; PR template requires the author to confirm each named file was reviewed

**The invariant:** Documentation drives the schema. The schema drives the validator. The validator drives the reference universes. Any PR that touches one layer without updating the downstream layers is rejected at CI. This is enforced structurally, not by convention.

**Permanent `/health-check` protocol addition:** Every health check run must include a drift audit covering: (1) do `meta.invest-gate.yaml` and `meta.spidr-gate.yaml` conditions match what `_pass3_invest.py` and `_pass3_spidr.py` actually check? (2) does every INVEST/SPIDR check have a reference universe fixture exercising its pass and fail paths? (3) does `docs/AUTHORING.md` describe every field currently in `meta.schema.yaml`? Any gap is a HIGH finding, not a MEDIUM. The taxonomy drift from May 2026 would have been caught in one health-check cycle under this protocol.

---

### 14. Spine Enforcement at Generation Time — Closing the Knowledge-Conflict Gap `[from SDD landscape research, 2026-06]`

Source: `docs/research/spec-harness-state-of-the-art.md` — an external survey of the spec-driven-development field (GitHub Spec Kit, AWS Kiro, Tessl, OpenSpec, BMAD, Google Antigravity, formal methods). Verdict: Story Complete's typed-graph approach is genuinely differentiated — no competitor models world-state or preconditions as first-class objects, or implements spec↔code conformance testing — but the core bet is not yet *cashed*. `CLAUDE.md § The Enforcement Principle` codifies the reframe this research produced: stop trying to get the model to *respect* the spine via prompting; make every override a deterministic, catchable graph violation instead.

The memo's priority-ordered gap list (§5.4), reconciled against what's already designed elsewhere so nothing here duplicates existing work:

- [ ] **Prioritize Continuity (Goal #9) as the enforcement mechanism, not just a paid-tier feature.** A conformance check that runs after generation and fails loudly is "the antidote to stubbornness" — the deterministic catch is what makes the spine non-overridable. **Resequenced 2026-07-10:** the Test Continuity arm is now Priority 7 in the Active Priority Stack.
- [ ] **Design closed-loop regeneration** — when a Continuity/validator check fails, feed the *specific* violation back as the next instruction (e.g. "`scene.X` precondition `Y` is no longer satisfiable; revise") rather than a generic "follow the spec." **Scheduled 2026-07-10:** ships alongside the Test Continuity at Priority 7 (an `--format agent` rendering of the already-structured violation list).
- [ ] **Build stability detection** — already designed in `docs/VISION.md` (Pass 4 audit logging: diff a node's Pass 4 output across two consecutive runs on an unchanged file; significant divergence flags an underspecified prompt or genuinely ambiguous prose). Designed, not built or scheduled.
- [ ] **Push schema-constrained generation as far up the authoring loop as possible** — the delegation-based design already resolves the authoring-ownership tension flagged in this file's "Retired: Authoring Change Set Model" note (Product Direction, above): the MCP server derives a JSON Schema constraint from `meta.schema.yaml` and returns it as part of a delegation prompt (`docs/VISION.md` § Authoring cost architecture); the *calling agent's own model* generates the constrained node draft and pays for the call — Story Complete never generates or writes. `module.llm-authoring` is already registered as `planned` (target_phase 4) in `nsm/meta.reasoning-modules.yaml` for exactly this. Not yet scheduled as a standalone milestone; needs reconciling against Goal #10's MCP tools inventory, where `scaffold_node`/`propose_edit` currently read as write-owning tools — a contradiction of the Retired note above them that this delegation model resolves once made explicit there too.

**Not yet decided:** whether this becomes its own phase or folds into Goal #9 / Phase 5 — flagged here so the four items aren't lost track of, not to force a sequencing decision today. *(Partially resolved 2026-07-10: items 1–2 are scheduled at Priority 7 of the Active Priority Stack; items 3–4 remain unscheduled.)*

---

### 15. Team Enablement — Internal Deployment Track `[active — added 2026-07-10]`

Everything required for a product & software engineering team to author and validate universes with Claude Code and Claude Cowork as the authoring surfaces. Engine-capability items below follow the standard development sequence (BUSINESS-RULES → self-model → meta → fixture → code); the self-model must describe each new tool capability in the same PR.

**Authoring instructions (prevention layer):** ✅ Complete (2026-07-11) — spec-repo `CLAUDE.md` template, Cowork project-instructions template, schema-derived authoring guide (`nsm_context.py guide`) with CI drift check (BR-G10), and both runbooks. See [CHANGELOG.md](CHANGELOG.md).

**Local tier (enforcement layer — no Docker; Pass 1–3 is stdlib + PyYAML):** ✅ Complete (2026-07-11) — `pyproject.toml` + three console entrypoints installable from a pinned tag; `docs/VERSIONING.md` release policy; PostToolUse hook generalized to spec repos; pre-commit hook template. See [CHANGELOG.md](CHANGELOG.md).

**PR gate:** composite Action ✅ Complete (2026-07-11) — `action.yml`; engine installed from an immutable wheel published per release; `contradicts` merge-block via branch protection. See [CHANGELOG.md](CHANGELOG.md).
- [ ] CI bot identity + write-back mechanics for `eval_result` nodes (Continuity output committed back to the spec repo — direct commit vs bot PR)

**Open schema decision — `rule.category` has no home for business logic** `[surfaced by Chronium, 2026-07-14]`

Every permitted `rule.category` value is a non-functional requirement: `accessibility`, `performance`, `physics`, `privacy`, `reliability`, `scalability`, `security`. The first real product to meet the validator wanted to express **business-logic** rules (`rule.booking-message-acknowledgement`, `rule.bundle-eligibility`) and the schema had nowhere to put them — two blocking Pass 1 findings, and the only thing standing between Chronium and a green Pass 1.

This is a genuine question about what a `rule.` node *is*, not a missing enum value. `rule.` was designed as the physics of the world — the NFRs that apply everywhere, declared once. Business logic is a different kind of claim, and admitting it to the same field may be the wrong move.

- [ ] Decide: extend `rule.category` with `business-logic` (schema bump, engine release, backfill), or hold the NFR boundary and model business rules another way (a distinct node type, or as `object` outcomes and scene preconditions). Resolve before the pilot — a real product hit this in its first hour, so the pilot team will too

**Ratification — DISABLED 2026-09-24** `[shipped 2026-07-17; disabled, not removed, 2026-09-24]`

Ratification is not earning its place. Source control already records who authorised a change and what changed, and a reviewed pull request is the approval, tied to real accounts, where a signature's `by` is free text. BR-S19 is DISABLED (schema v1.20; see [CHANGELOG.md](CHANGELOG.md)). `nsm-ratify` still writes the block, Pass 1 does not verify it, and a universe carrying any `ratified` block gets one inform saying so. The Chronium migration (re-signing 11 nodes under the engine hash) is dropped: there is nothing to migrate to while the engine does not check signatures.

Deferred — only if ratification is ever switched back on:
- Re-enabling is a decision, not a fix: flip `_pass1.RATIFICATION_ENABLED`, restore BR-S19 to ACTIVE, and flip `test.stale-ratification-signature` back. **BUG-A14 must be fixed first** — ADR 0006 makes the canonical form permanent from the first signature that matters
- The planned `verified_by: judgement` escape hatch was to be approved through `ratified`. Its approval now needs another route, most likely a CI check that the PR adding a `judgement` outcome was approved by the product owner — decide that when the hatch is built

**Deferred — the dependency-ordered worklist.** Chronium's `build-ratification-order.mjs` is a topological sort over the graph the validator already loads (objects ordered by inbound reference count). It is an optimisation against rework, not a correctness requirement — the per-node hash holds regardless of signing order. It stays in Chronium until a second consumer wants it, and may never move.

**Pilot:**
- [ ] Pilot universe: ingest one real product area via `/new-universe`; green Pass 1–3; forward-spec one live feature before implementation
- [ ] Two authoring workshops (PMs in Cowork; engineers in Claude Code consuming serializer slices + `nsm-context export`)
- [ ] Cowork connector decision — moved to Goal #17, which owns the option space, the fact-find that decides it, and the plugin packaging the pilot's PMs install
- [ ] Test-runner adapter selection for `eval-writer.py` — deferred until the pilot team's stack is known
- [ ] **Governance adoption metrics baseline (found 2026-07-18):** `VISION.md` § Community Plugin Wave 2 names three metrics — how long a sync alignment meeting currently takes to resolve a spec question, a target ratio of spec-gap-detected-in-<5-minutes-via-harness vs. N-days-of-implementation-rework, and clarifying-questions-per-sprint before/after the spec graph is in active use. The pilot is the first place these are measurable; capture the pre-pilot baseline before the pilot starts, or the comparison has nothing to anchor to

**Governance prerequisite:**

*License — resolved 2026-07-11.* The repo is dual-licensed: engine under PolyForm Internal Use 1.0.0, schema/templates/docs under Apache-2.0. PolyForm explicitly grants internal business use, so **a colleague or company CI running the engine is now permitted by the license itself** — no bespoke grant letter is required for internal use. Reselling it, or offering it to third parties, still requires a commercial license. See [LICENSING.md](LICENSING.md).

*Ownership — still open, and it is the real blocker.*
- [ ] **Prior-inventions exclusion in the employment agreement.** Invention-assignment clauses typically claim work "related to the company's business." Deploying a personally-owned engine into an employer's core engineering process, without a written acknowledgment that Story Complete is pre-existing IP retained solely by Marc, creates ownership ambiguity that a permissive license does not fix — and arguably worsens, by removing the friction that would force the conversation. Secure this **before** the pilot, at offer stage, where it is a routine ask. Requires an employment-IP attorney; not a repo change.
- [ ] **Engine contribution policy.** A colleague fixing a validator bug on company time creates a company-owned commit inside a commercially-licensed engine. Either route all engine changes through Marc, or require a CLA. `docs/LICENSING.md` currently states that the engine accepts no external contributions — enforce that, or replace it with a CLA before the pilot, not after.

---

### 16. Context Substrate Landscape — Derivability and a Stronger Kernel `[from landscape research, 2026-07-12]`

Source: `docs/research/context-substrate-landscape.md` — a survey of adjacent approaches that organise context into a validated substrate for downstream consumers (spec-driven development tools, Palantir's Ontology, SHACL, policy-as-code, Pact, architecture fitness functions, Terraform, GSN assurance cases, EARS, dbt, agent-harness context files, neurosymbolic verification). It is the second landscape pass; Goal #14 is the first.

**What changed since Goal #14:** (1) Kiro now ships *derived* contradiction detection (EARS → SMT), but has no domain model of what is impossible — Story Complete *is* that model; (2) a 138-repo study found LLM-generated context files *reduce* agent success at +20% cost — whole-universe injection is on the wrong side of that result; (3) the neurosymbolic literature converged on "LLM proposes, symbolic core disposes" — the threat is a competitor with a stronger symbolic core, not models learning to self-validate.

**The defensibility claim this research supports:** every other tool in the field validates one artifact at a time — Kiro within a single feature spec, Pact at a single integration point, ArchUnit within one codebase. Story Complete validates the relationships *between* artifacts. That ground is genuinely unoccupied. It stays defensible only if the graph becomes **derivable** rather than hand-authored, and the kernel becomes **stronger than reachability**. Stated in full as [VISION.md](VISION.md) § The Moat — the two conditions there are candidates #1 and #2 below; the rest of this list is improvement, not moat.

**Candidates, ranked. Sequencing not yet decided — see the note below.**

| # | Candidate | Borrowed from | Addresses | Effort |
|---|---|---|---|---|
| 1 | Universe ingest / graph derivation | Terraform `import`; Kiro auto-formalization | Authoring cost (the existential threat) | High |
| 2 | Derived contradiction detection (SMT) | Kiro deep spec analysis | Symbolic core strength | High |
| 3 | Task-scoped context export by default | Repository-context-file study; own `CLAUDE.md` | Authoring cost; context rot | Low |
| 4 | Selective validation (changed nodes + downstream closure) | dbt `state:modified+` | Gate latency → adoption | Low |
| 5 | Conformance ledger + `can-i-merge` | Pact Broker `can-i-deploy` | Turns Continuity from report into gate | Medium |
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
- [ ] **Two narrower export-scoping asks named in `VISION.md` but not carried into either cheap win above (found 2026-07-18):** a `--perspective` flag on export/Pass 4 that suppresses content tagged for other audiences (e.g. `dm-only` in Curse of Strahd — the "World Anvil insight — scoped content overlay" note), and a `--depth`/`granularity` parameter bounding graph-traversal distance on export (World Anvil Opportunity Map, target phase 3). Both are scoping mechanisms adjacent to #3/#4 — fold them into that work rather than scheduling separately.

**Not yet decided:** whether #1 becomes its own phase, folds into Goal #3b, or supersedes the Brownfield Test Suite Audit; whether the `z3-solver` dependency is acceptable; and whether #3 and #4 are promoted into the Active Priority Stack ahead of the pilot (Priority 6). Logged here so the candidates are not lost, not to force a sequencing decision today.

**Positioning note:** the reference universes prove domain-agnosticism internally. To a VP Engineering evaluating a governance tool, `curse-of-strahd` as the largest universe in the repo carries a silent positioning cost. Worth a deliberate decision about the shop window rather than an accidental one.

---

### 17. Cowork Authoring Surface `[active — Priority 7; added 2026-07-21, resequenced 2026-08-29]`

Everything required for a product manager to author and validate a universe from Claude Cowork. This is the PM-facing half of Goal #15: engineers get Claude Code, which is solved — hooks, CLI, pinned engine, merge gate. PMs get Cowork, which today has **one markdown template and no delivery mechanism**.

**What Cowork actually is, verified 2026-07-21.** The prior plan was written against assumptions that no longer hold.

| | Local session | Remote session |
|---|---|---|
| Agent loop | On the device | Anthropic infrastructure |
| Connected folder | Direct read/write on host | Files stay on device, **processed on Anthropic's servers** when accessed |
| Local MCP servers | Supported (`claude_desktop_config.json`) | **Do not run** |
| Sandbox network | Org egress settings | **None by default** — no private, internal, link-local or cloud-metadata addresses |
| Delivery | Plugins from a marketplace (GitHub `owner/repo`, or an uploaded custom plugin) | same |

**Which plugin components actually work in Cowork** — this is the constraint that shapes the whole design:

| Component | Path in plugin | Works in Cowork |
|---|---|---|
| Skills | `skills/<name>/SKILL.md` | ✅ |
| Slash commands | `commands/` | ✅ |
| MCP servers | `.mcp.json` | ✅ (passed via `--mcp-config`) |
| Hooks | `hooks/hooks.json` | ❌ **silently skipped** — see the enforcement note in Product Direction |

Manifest is `.claude-plugin/plugin.json`; a marketplace repo carries `marketplace.json`; `claude plugin validate` checks both.

Three consequences that are easy to miss. An org admin can disable local MCP fleet-wide via the MDM flag `isLocalDevMcpEnabled`, so its availability is **not Story Complete's decision to make**. Plugin hooks do not fire, so the enforcement tier is the PR gate. And plugin support in Cowork is beta with plugins **saved locally per machine** — org-wide sharing and management are stated as coming, so a pilot may have to distribute by marketplace URL or uploaded file per person rather than by admin push.

**The option space, which is three-way and not two-way:**

| Option | How it works | Cost | Fails when |
|---|---|---|---|
| **A — local MCP on host** | `tools/mcp_server.py` registered in `claude_desktop_config.json`, reading the connected folder | Zero hosting, zero transmission | Remote sessions; or MDM disables local MCP |
| **B — sandbox-local** | The session installs the engine wheel and runs `nsm-validate --path` | Zero hosting | The remote sandbox has no network by default, so the install may be impossible — **untested, and the prior plan assumed it would work** |
| **C — hosted remote MCP** | Supabase + Fly per Goal #10 | Paid, and the transmitting tier | Nothing — it is the only option that survives remote sessions with local MCP off |

**The fact-find that decides it is a question for the pilot org, not a build:** which session mode the team uses, and whether `isLocalDevMcpEnabled` is on. Until that is answered, building B or C is speculative and provisioning C spends money against an unknown. Option A and the plugin are true in every branch.

**The buildable core: ✅ Complete 2026-07-21** — `nsm-mcp` as the fifth console entrypoint; `plugin/` built from its sources by `tools/build_plugin.py`; BR-G18 ACTIVE; the self-model's Obsidian node deprecated and `object.cowork-authoring-surface` authored in its place, with the silent-skip failure mode modelled as a scene; a `Plugin conformance` CI job gating drift and manifest validity. See [CHANGELOG.md](CHANGELOG.md) and [the implementation plan](plans/cowork-authoring-surface-implementation-plan.md) (steps 1–6).

Everything below needs a live Cowork session, a decision, or the pilot org — none of it is blocked on code.

**What needs to be built:**

- [ ] **Watch `anthropics/claude-code#27398` and #63360** — if plugin hooks start firing in Cowork, the Cowork tier can become a real enforcement tier and this goal's central constraint is lifted. Until then, no hook ships that is believed to enforce, and `tests/test_plugin_build.py::test_no_hooks_are_shipped` is what holds that
- [ ] **Licence + marketplace decision — deferred to a public launch phase (decided 2026-07-21).** The plugin bundles the MCP server, which is *engine* under PolyForm Internal Use, not Apache-2.0; distributing the plugin distributes the engine, so a marketplace repo inherits the engine's terms and cannot be public. **The decision is not needed yet**: Marc is the only user, the GitHub repo stays private, and installation is local. The condition that reopens this is the first non-Marc installation or the repo going public — whichever comes first. Until then the requirement is only that local install works without a marketplace. `docs/LICENSING.md` still needs the line, because the constraint is true now even though the decision is not due
- [ ] **Option A prototyped end to end** — connected folder → `validate_universe` → findings the PM can read, in a real Cowork local session
- [ ] **Option B viability test** — can a remote session install the engine wheel with no network? A yes/no that costs an afternoon and removes a whole branch from the option space
- [ ] **PM write-back mechanics** — connected folder → branch → PR, without the PM meeting git. Currently undefined; `templates/cowork-project-instructions.md` never mentions version control, and the repo's own workflow forbids committing to main. Distinct from the `eval_result` bot write-back item in Goal #15
- [ ] **Findings translation** — the Cowork template instructs the model to translate validator output into plain language, which is persuasion again. Candidate: a `--format pm` rendering by deterministic template, the same shape as `--format agent`. Decide whether it is worth a flag or whether the skill instruction is honest enough here
- [ ] Session-mode fact-find with the pilot org (blocked with the pilot itself, Goal #15)

**Deliberately not being built yet:** Supabase and Fly provisioning (Option C only, and the fact-find has not run); any Cowork-side enforcement mechanism (the PR gate is the gate).

**Self-model drift this surfaced — closed 2026-07-21.** `object.obsidian-plugin` was `status: active`, declaring four outcomes for a capability Product Direction retired. The self-model was asserting a live capability the roadmap had killed — the drift the required sequence exists to catch, found again in the self-model rather than in code. Both it and its scene are now `deprecated`, and `object.cowork-authoring-surface` carries the role.

**Two engine limits this surfaced — both closed 2026-07-21.** Both were found by using the product on its own self-model, and neither was worked around: the typed precondition story boundary (BR-I1 widened to resolve across the story graph) and `status: deprecated` on an object (BR-DP1/BR-DP2, schema v1.18). See CHANGELOG. Fixing the second turned up a third limit, which is still open:
- [ ] **Circular `follows_from` among stories is undetected** (found 2026-07-21 while
  implementing the cross-story precondition widening). Check 3.1
  (`_p3_check_circular_follows_from`) is invoked with `c.scenes` and reads scene edges
  only — a story graph where A follows B follows A is legal today and nothing reports it.
  It was assumed blocked while writing the closure helper, which is why the traversal is
  a per-story BFS rather than a memoised DFS: on a cyclic graph a memoised walk returns
  answers that depend on file iteration order, so two stories in one cycle would disagree
  about what precedes them.
  **Now cheap.** `graph.find_cycle(edge_type, among=...)` is written and tested, and is
  generic over edge type precisely so this class of gap stops happening — cycle detection
  written against one node type is why nobody decided stories were exempt, they were just
  never asked about. What remains is the check itself, a BR decision on severity (scene
  cycles block), and a fixture

---

### 18. Domain-Driven Design — Strategic Vocabulary and the Cross-Universe Layer `[from DDD map, 2026-07-30]`

Source: [`docs/research/domain-driven-design-map.md`](research/domain-driven-design-map.md) — a survey of Domain-Driven Design (Evans 2003; Vernon 2013) against Story Complete's existing concerns. It is the section [`modelling-standards-map.md`](research/modelling-standards-map.md) was missing, and — the finding that reframes the whole thing — DDD's **Ubiquitous Language** is the uncredited origin of that document's own headline conclusion ("vocabulary first").

**Why DDD is safe to borrow deeply from.** Every other standard surveyed carries a format that tempts the graph across the `modelling-standards-map.md` § 0 line ("vocabulary and export targets, never the internal model"). DDD carries none — no notation, no metamodel, no tooling gravity. There is nothing to be "valid DDD" against, so the adoption can go deeper than any lettered standard without inheriting the MDD ceiling. The corollary is the § 5 non-adoption below: DDD's *tactical* half (Repository, factories) is an OO-runtime trap for a tool that has no runtime, and one item of it contradicts a decided ADR.

**Three tiers — only the third is a validator capability change.** Sorted by the `CLAUDE.md` required-sequence test (BUSINESS-RULES → self-model → meta → fixture → code), which applies only to tier 3:

**Tier 1 — free naming of what already exists (prose + vocabulary; no BR, no schema, no fixture):**
- [ ] **Fold strategic DDD into `modelling-standards-map.md`** — Ubiquitous Language (as the source of its own conclusion #1), Bounded Context → the universe, Aggregate → the story over its scenes, Core-Domain distillation; plus a § 5 note that DDD's tactical half is deliberately not adopted
- [ ] **Add four terms to `borrowed_vocabulary`** in `universes/story-complete/canonical-glossary.yaml` (currently seven): *ubiquitous language* → the glossary + `meta.domain-vocabulary.yaml`; *bounded context* → the universe; *aggregate* → the story over its scenes; *context map* → the planned cross-universe layer. Each with origin and mapped field, matching the existing entries
- [ ] **One-line reinforcements** — note in the glossary's `event` entry that the term has two lineages (Event Modeling *and* DDD domain events, § 3.3); and that DDD locates the invariant *at the aggregate root*, reinforcing (not replacing) the Design-by-Contract citation on Rules #3/#6

**The self-model relationship these name, worth stating once:** a **universe is a bounded context** — which is why glossaries are per-universe (unifying bounded-context languages is the classic DDD anti-pattern, not an oversight), and why `genre_profile` is a bounded-context *type*. A **story is an aggregate root** over its `scenes[]` — which is the principled answer to why Rule #6 satisfiability is scoped to the story and not the universe (the story is the consistency boundary; cross-boundary continuity travels by `world_effects` → `entry_conditions`). Neither needs code.

**Tier 2 — a positioning claim, not just a relabelling:**
- [ ] Story Complete has an **enforced** ubiquitous language (a registry with a Pass 4 drift warning) where most DDD practice has a wiki and a senior reviewer. That is "persuasion → enforcement" applied to vocabulary — a demonstrable difference. Candidate for the positioning work already open in Repository Health (the `modelling-standards-map.md` § 6 item 3), not a separate publication

**Tier 3 — the one new capability: a Context Map across universes `[decision-gated; do not build speculatively]`.** All connection types today are within-universe; the relationships *between* universes (shared kernel = `nsm/meta.*`; published language = the serialized universe; customer-supplier = self-model ↔ tool; conformist = a consuming repo via `.story-complete.toml`; anti-corruption layer = Continuity extraction + reasoning-module contracts) exist but are modelled nowhere. Naming them as data the engine reads would let the validator compute over them.
- [ ] **Decide whether inter-universe relationship modelling is in scope at all**, and on what trigger. Universes are deliberately independent today; adding cross-universe edges expands what the graph claims to govern. The honest trigger is a *real* need — a second universe consuming another's published language, or a shared-kernel change whose blast radius (Goal #13's "backfill across all active universes") is painful to compute by hand. Until then this is a lever with nobody standing on it
- [ ] **Resolve the overlap before designing** — Goal #16 candidate #9 (kinetic layer / node `exposures`, impact analysis past the repo boundary) and candidate #6 (declarative genre profiles as data) are adjacent. Decide whether the context map stands alone, folds into #9, or expresses through genre profiles, so this does not duplicate work already queued
- [ ] **If built, it follows the full required sequence** — a BR ID for the cross-universe relationship check; a self-model node describing it; `meta.context-map.yaml` (or a field on the `universe.` governance node — an open choice) plus a new connection type in `meta.connection-types.yaml`; a fixture; then code. It obeys § 0: a typed declaration the engine reads, never a format the graph must conform to. The payoff a shared-kernel change enumerates its downstream re-validation set as a graph query, and published-language dependencies pin one universe's `entry_conditions` to another's `world_effects` (Rule #6 satisfiability across the universe boundary for the first time)

**What is deliberately not adopted (`domain-driven-design-map.md` § 5):** the Repository / persistence abstraction (contradicts [ADR 0009](decisions/0009-the-universe-graph-is-the-directory.md) — the universe graph *is* the directory, no persistent state); Entity vs. Value Object as schema fields (a teaching lens, not a check); factories / domain services as node types; hexagonal / CQRS infrastructure (the one useful idea in that cluster — a translation boundary — is already the determinism boundary); and DDD as an internal-model conformance target (the § 0 rule).

---

### 19. Bug-Hunt Remediation — the 2026-08-28 sweep `[Critical/High cluster = Priority 6; tail unsequenced]`

Full analysis, per-finding code anchors, failure scenarios and fix instructions:
[`plans/bug-hunt-remediation-2026-08-28.md`](plans/bug-hunt-remediation-2026-08-28.md). Repro
tests are on `main` in `tests/test_bughunt_repro_2026_08_28.py` (PR #174), gated behind
`STORYCOMPLETE_BUGHUNT=1`. **Each fix un-gates its own repro** — deleting the `@bughunt`
decorator is what turns the proof into a permanent regression test, and is part of the fix,
not a follow-up.

**28 findings — 21 verified by a failing test, 7 code-read only.** One (the macOS `realpath`
item) was already open in Repository Health; this sweep sharpened its failure mode rather
than finding it.

**The structural finding, which outranks any single item.** The 2026-07-21 sweep named its
own lesson — *a correct fix that lands on one branch and not its sibling* — and it recurred
inside the fix that lesson produced. **BR-G19 was implemented on `_cli._main`'s
all-universes branch and neither of its two siblings**, and `action.yml` runs one of the two
it missed. Four more findings share the shape. The ratchets below are aimed at the class, not
the instances; they matter more than the fixes.

**Priority 6 — the Critical + High cluster (shipped, in-use surfaces):**
- [ ] **BUG-A01 ⚑ — Continuity claims `pass` over evidence it never gathered.** When a scene's covering tests have no entry in `results[]`, `continuity_check` skips BR-CT8 for it and still reports `result: pass` and `answered: ["coverage", "pass/fail"]`. Its known cause (BUG-A02, the extractor dropping class-based results) is fixed; the reporting hole is not. **Ruled 2026-09-24: option (b)** — list unjudged scenes in `conformance_unknown`, emit a finding when a non-collection-only suite judged none of a scene's tests, and drop `"pass/fail"` from `answered` whenever anything is unknown; no report version bump. Blocks Priority 9
- [ ] **BUG-A04 ⚑ — `resolution_note: ""` or `null` clears a Rule #4 merge block.** Presence-tested, never read. **Ruled 2026-09-24: both endpoints** must carry a non-empty `resolution_note`; the self-model is right and the code grows to match. Measured — the corpus has exactly two `contradicts` edges, both deliberate, so the ruling changes zero verdicts
- [ ] **BUG-A06 ⚑ — a scene with null `primary_character`/`location`/`object` passes Pass 1 and Pass 2 clean.** Pass 1 tests key presence; Pass 2 skips a falsy ref. Both halves need fixing or the hole stays open. **Ruled 2026-09-24: present-but-empty blocks** — a required field means a concrete value

**Unsequenced tail — 11 Medium/Low, grouped as they should be fixed:**
- [ ] **BUG-A07 — an explicit JSON `null` in a list field crashes the validator** with an uncaught `TypeError` at 19 unguarded `.get(k, [])` sites. Fails closed, but hands the author a traceback instead of a finding
- [ ] **BUG-A08/A09/A15 ⚑ — one milestone pass, three defects.** `v1` ≠ `v1.0`; `v2.0-rc1` sorts *after* `v2.0`; an empty milestone means "evergreen" in two places and "later than everything" in a third. Measured: **no node in any universe declares a milestone**, so this is a latent defect in a shipped feature — the cheapest moment it will ever be to fix, and the ⚑ (what is a legal milestone string?) is free today and a migration later
- [ ] **BUG-A10 — `status: null` silently disables BR-DP2**, a sixth answer to the participation question in the module that imports `_participation` for exactly that reason. The existing ratchet cannot see it: its regex is anchored on the identifier `header` and `_pass2` names its local `h`
- [ ] **BUG-A11 — a condition whose `satisfied_by` names only stub/deprecated scenes passes BR-I13**, the check whose stated purpose is "no scene produces this world state". Gets only the first half of `_participation`'s two-directional rule
- [ ] **BUG-A12/A13 — Pass 4 silently no-ops** on an assertion whose subject does not resolve, and on an unrecognised assertion `type`. Verbatim the defect `test_fixture_contract.py` was written for one layer up. A13's fix is to register the type vocabulary so BR-S17 enforces it, rather than adding an `else`
- **BUG-A14 — parked, not open.** Moving body text across the header fence leaves the content hash unchanged. It only mattered while signatures were being checked; ratification was disabled 2026-09-24, so it is now a precondition of re-enabling (§ Ratification, above) rather than work to schedule. Its repro stays gated. One residual: `sealed` (BR-S21, still ACTIVE) uses the same hash, so an edit to an eval_result that *only* moves existing text from above its header to below it (or back) would not break the seal. Small — eval_results are tool-written, and any added, removed or changed text still breaks it — but real, and fixing A14 closes it too
- [ ] **BUG-A16/A17 — the pre-commit hook exits 0 without validating** on a delete-only commit (`--diff-filter=ACM` excludes `D`), and on macOS where `realpath --relative-to` does not exist and the fallback substitutes a guessed prefix. A17 supersedes the Repository Health entry above
- [ ] **BUG-A18 — the fixture corpus can shrink in silence.** Nothing pins the count, so a deleted fixture leaves `--test` reporting "All fixtures passed" over a smaller corpus. Fix: `fixture_count: 109` beside the existing `schema_version` pin in `nsm/test/CORPUS.yaml`

**Ratchets — the point of the exercise (`plans/…-2026-08-28.md` § Ratchets):**
- [ ] No module reads a list header field as `.get(k, [])` without `or []` (BUG-A07 — 19 offenders today)
- [ ] Widen `_RAW_STATUS_READ` so a local rename cannot defeat it (BUG-A10)
- [ ] `_is_typed_precondition` has exactly one definition — `tools/serialize.py` currently carries a hand copy that agrees today, in the same file BUG-07/08 lived in
- [ ] Presence-not-value: no gate is cleared by a key alone (BUG-A04, BUG-A06, and the still-open BUG-33)

**Infrastructure gap this sweep hit:** `requirements-dev.txt` is `pytest` + `pip-audit` only — no coverage plugin, no `hypothesis`, no mutation tester, so neither aiming tool the method calls for was available and targeting was done by hand.
- [ ] Add `pytest-cov` and `hypothesis` to `requirements-dev.txt`; run a scoped `mutmut` pass over `nsm/_pass3_*.py` and `tools/continuity_*.py` to aim the next sweep. `hypothesis` alone would have found BUG-A08/A09 as one class rather than two instances

**Where the third hunt starts (§ Areas not swept):** `nsm/_meta.py` (441 lines, decides every gate's severity, unread) is now what `_pass3_*` was to the last sweep. `nsm/_variables.py` has now been named as unswept by **two** consecutive hunts. Also unread: `tools/nsm_context.py`, eight `_pass3_*` modules, `_rename.py`, and all of `scripts/`.
- [ ] **Phase 0 correction for the next hunt:** read `docs/ROADMAP.md` § Repository Health as chartering input. This sweep did not, and re-filed a known open item (BUG-A17) as a find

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
- [ ] **Verify `tools/visualize.py` against `VISION.md` § Deterministic Visualized Graphs (found 2026-07-18):** that section states deterministic swimlane rendering as a hard design constraint — chronological (`follows_from` depth) as the horizontal axis, character/domain grouping vertically, node size weighted by `prominence`, `contradicts` edges in a distinct visual register, same structure always producing the same layout. Confirm the current implementation actually does this rather than force-directed layout; if it doesn't yet, this is an open capability gap, not a documentation gap

---

## Production Infrastructure

**Current:** Schema in GitHub + local MCP server. Zero hosted infrastructure required during development.

**CI/CD — complete:** GitHub Actions workflow, `--format json` flag, `pip-audit`, PostToolUse hook, `status: draft` suppression, story-scoped authoring protocol in `CLAUDE.md`.

**CI/CD — remaining:**
- [ ] GitLab CI template: equivalent workflow for GitLab-hosted universes

**Public presence:**
- [ ] GitHub repository (public): permanent URL; working validator; forkable — publish after Piece 2 article
- [ ] Domain and landing page: minimum viable landing page before Phase 4 hosted launch

**Hosted infrastructure:** none. The Supabase/Fly.io plan was retired on 2026-07-22 with the hosted transport (Goal #10). Both shipped surfaces — the stdio MCP server and the in-runner GitHub Action — cost nothing to run and store nothing remotely.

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

An existing test suite implicitly encodes an NSM graph (Given/When/Then ↔ preconditions/interaction/outcomes; `world_change` is what BDD asserts implicitly but never declares). Extracting it surfaces orphaned, redundant, and contradictory tests plus coverage gaps.

- [ ] Extraction pass (runner output → draft scene nodes) → graph construction (inferred `follows_from`) → spec overlay (Pass 3 coverage gap report) → `world_change` authoring pass (the human value-add) → published case study
- Note: Goal #16 candidate #1 (universe ingest) is the general case this is a special case of — unification decision pending there

### Graph Delta Analysis (`--diff` mode) `[priority]`

*Directly addresses the brownfield change-communication gap; closes Story Complete's clearest disadvantage relative to delta-first SDD tools.*

- [ ] Reachability regressions: stories reachable before the change and not after
- [ ] New contradictions introduced: `contradicts` edges that did not exist in the prior state
- [ ] Downstream confidence impact: scenes whose precondition chains pass through a modified scene
- [ ] Coverage regressions: objects or characters that had scene coverage before and do not after

---

## Roadmap Phases

Phases 0, 0.5, 1, and 3 are ✅ complete — one-line summaries live in the Phase Status table at the top; full detail in [CHANGELOG.md](CHANGELOG.md).

### Phase 4 — Hosted Validation Service `[shelved — 2026-07-22]`

The hosted transport and its Supabase API-key backend were removed, not deferred (Goal #10, [CHANGELOG.md](CHANGELOG.md)). Reviving this phase starts with an auth decision, not with the deleted code.

### Phase 5 — Continuity `[planned]`

Test Continuity, Architecture Continuity, Experience Continuity. Stateful hosted universe model. See Goal #9 for full checklist.

### Phase 6 — Execution Connectors `[planned]`

Jira story/scene/outcome sync, Gherkin export, bidirectional status. See [VISION.md](VISION.md) for full spec.
