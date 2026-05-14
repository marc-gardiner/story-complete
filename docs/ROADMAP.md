# Story-Driven Development — Product Roadmap

## What We Are Building

A **collaborative narrative product modeller**. Teams design their products as a graph of stories — rich characters, locations, objects, scenes, stories, arcs, and world rules — with an LLM-powered authoring assistant and a multi-pass validation pipeline that enforces structural integrity, cross-file consistency, and narrative coherence.

Story Complete occupies design space that no existing tool fills: typed directed edges between narrative nodes, world rules as first-class physics, and scenes as self-contained eval fixtures. This is the primary differentiator identified by analysis of competing approaches (including World Anvil, which explicitly declined to build typed edges despite sustained user demand).

---

## Human Experience Principles

These are declared counter-decisions to the failure modes of heavy AI-augmented process. They are as closed as the Foundational Decisions below. Story Complete is optimised for the human experience of working with AI, not for the completeness of the process artefact set.

### 1. The spec is the test. There is no second document.
The scene is the fixture. Expected outcomes are the assertions. Adversarial cases are the edge-case suite. No separate Gherkin file, no separate test plan, no separate acceptance criteria document. Any process that requires a human to generate a second document from the first has already failed — it means the first document was not the real spec.

### 2. Human gates exist only for genuine design decisions.
A gate that can be resolved by reading the artefacts is not a human gate — it is a validation pass. Human review is reserved for `contradicts` connections (unresolved design decisions) and explicit PM overrides of INVEST/SPIDR hard blocks. Everything else is automated. Gate fatigue is not a scaling problem; it is a design failure that emerges when validation is outsourced to humans.

### 3. The file is the context. There is no handoff document.
A decision that must be communicated in a separate handoff doc was not captured in the spec. Story Complete solves this upstream: the `decision_log` field on story nodes captures design reasoning at the moment it is made, in the file where it belongs. Downstream tools read the file. Context is never reconstructed from memory or from a separate document.

### 4. The primary risk is building the wrong thing faster.
AI does not change what rigorous design requires. It changes how fast poor design reaches production. Story Complete's validation pipeline — precondition satisfiability, contradiction detection, coverage gaps, INVEST/SPIDR gates — exists to ensure that what AI accelerates is the right work, not just any work.

### 5. The harness answers a question nobody else is answering.
Current tooling conflates two questions: "does this feature work?" and "does the product make sense?" The first question is answered by tests. The second question — reachability, completeness, contradiction, transitivity — is answered by the story graph. A story that cannot be reached from any valid entry point isn't a missing test. It's an architectural incoherence. A decision branch with no coverage for its failure case isn't a test gap. It's a deferred design decision that someone forgot to make. Story Complete makes these visible before a line of code is written.

---

## Story Spine and Emotional Arc

The story spine is a structural pattern from dramatic writing: a sequence of beats that identifies the events and emotional experience of a character at each significant moment in the narrative. The beats are not a plot summary — they are an emotional map. "Once upon a time... Every day... Until one day... Because of that... Because of that... Until finally... And ever since then." Each beat names both what happens and what the character feels or decides as a result.

This is directly relevant to SDD. The scene is the atomic unit of the story graph. But scenes as currently modelled capture what happens and what changes — not the emotional register of the character moving through them. A story can be structurally valid (all preconditions satisfied, all world changes produced, no contradictions) and emotionally incoherent: the character arrives at the results page in a state of anxiety, has a perfectly successful matching experience, and the story never acknowledges the transition from anxious to confident. The emotional arc is a design gap, not a missing test.

The emotional arc across a story is the sequence of character states — internal, affective, not just systemic. The scene already captures external state change (`world_change`). The story spine captures internal state change: what the character is feeling at the start of each scene, and how that feeling shifts as a result of what happens.

**What this means for the schema:**

`scene.character_state` — the character's emotional or motivational state *entering* this scene. Not the system state (that is `preconditions`) — the internal state. How is she feeling? What is she expecting? What is she afraid of? This is what the character brings to the interaction before the scene begins.

```json
"character_state": {
  "emotional": "anxious",
  "expectation": "results may not reflect her actual skills",
  "fear": "the system will show her jobs she is obviously underqualified for"
}
```

`scene.character_state_after` — the character's internal state *leaving* this scene on the happy path. The world_change captures what the world is different. This captures what the character is different.

```json
"character_state_after": {
  "emotional": "cautiously hopeful",
  "shift": "the relevance signal made the ranking legible; she understood why the top result ranked first"
}
```

`story.emotional_arc` — an ordered array of beat declarations on the story node, naming the emotional beat at each scene in the story. The beats form the spine. A story with no emotional arc declared is a sequence of world state changes, not a story.

```json
"emotional_arc": [
  { "scene": "scene.profile-completion", "beat": "investment — she put effort in; the system now owes her something" },
  { "scene": "scene.first-match-encounter", "beat": "reckoning — does what came back match what she put in?" },
  { "scene": "scene.match-explanation-review", "beat": "recognition — she understands why, not just what; trust is conditional" },
  { "scene": "scene.saving-a-result", "beat": "commitment — she saved something; she has a next step" }
]
```

The beats name the emotional event, not just the plot event. A story whose emotional arc reads "does task, does task, does task, completes task" has not been written as a story — it has been written as a checklist. The beat at each scene should name something that could not be inferred from the scene title alone.

**Validation implications:**

- A story with `emotional_arc` declared can be checked by Pass 4 for arc coherence: does the prose of each scene support the declared beat? Does the character state after one scene make sense as the character state entering the next?
- A story with a broken emotional arc — where the character arrives at a scene in an emotional state inconsistent with the previous beat — is a Layer 3 defect. The structure validates; the story does not hold.
- The `character_state` field on scenes, when present, becomes the ground truth for emotional consistency checking: Pass 4 can compare `scene[n].character_state_after` against `scene[n+1].character_state` and flag mismatches.
- Genre profiles affect emotional arc validation: `product-spec` makes `emotional_arc` optional with a warning if absent; `serialized-drama` makes it required; `episodic-comedy` may declare emotional beats that deliberately contradict the previous story's arc (the reset is the joke).

**Roadmap placement:**

`character_state`, `character_state_after`, and `story.emotional_arc` are schema v1.3 additions. They are additive — existing nodes without these fields continue to validate. They become required fields under the `serialized-drama` genre profile.

Pass 4 emotional arc coherence check is a Phase 3 reasoning module: `module.emotional-arc-review`. Input: the story's declared `emotional_arc` beats + the prose of each referenced scene. Output: whether the prose supports the declared beat at each scene, and whether the arc transition from beat to beat is coherent.

---

## Foundational Decisions

These decisions are made and closed. They are not revisited without a documented reason.

### 1. SDD is the design layer. Jira is the execution layer.

SDD produces a validated product model: characters, stories, scenes with verified precondition chains, adversarial coverage, and no unresolved contradictions. That model is the input to implementation planning. The transformation from product model to implementation plan — breaking stories into tasks, estimating, sequencing — is a distinct, highly technical step that happens downstream.

Jira integration is a future connector, not a core concern. When built, it is a sync layer: SDD-validated stories flow into Jira as well-formed tickets. Jira is never the authoring surface. SDD is upstream.

### 2. The file is the unit of storage.

One markdown file per node. Files are the canonical source of truth. A derived graph index is maintained for querying, validation, and collaboration — but when the index and the files diverge, files win and the index is rebuilt.

This gives portability, version control, LLM-native authoring, and human readability without a database dependency at the core.

### 3. The format is JSON front matter + markdown body.

The structured header block is JSON: schema-validated, reliably generated by LLMs, unambiguous to parse. The narrative body is markdown: free-form prose with `{{variable.path}}` interpolation for cross-file consistency.

Variable interpolation is the bridge between structure and narrative. A scene that references `{{character.name}}` and `{{character.context.work_experience}}` cannot describe the character inconsistently — it reads from the character file. Cross-file consistency is enforced by construction for any value expressed as a variable.

### 4. Validation is multi-pass with a strict determinism boundary.

```
Pass 1 — Structural       JSON schema conformance, required sections present
Pass 2 — Reference        All node IDs resolve to existing files
Pass 3 — Semantic graph   Precondition satisfiability, circular dependency,
                          coverage, unresolved contradictions
Pass 4 — LLM reasoning    Free-prose consistency, character coherence,
                          adversarial coverage adequacy
```

Passes 1–3 are deterministic and fast. Pass 4 is the only LLM call. It runs with injected structured context — resolved variable values, character attributes, world rules in effect — so the reasoning task is constrained rather than open-ended.

### 5. Distribution strategy: Obsidian plugin + Claude plugin → standalone → execution connectors.

**Obsidian plugin and Claude plugin first — in parallel.** The SDD file format is natively readable in Obsidian. The Obsidian plugin adds node templates, variable rendering, validation results, and graph view enhancements. The Claude plugin surfaces the authoring assistant and Pass 4 reasoning conversationally, directly in Claude.ai — no file system required. Both target the same Phase 4 milestone. They reach different users: Obsidian reaches document-native teams; Claude reaches anyone already working with AI.

**Standalone web application second.** Adds real-time team collaboration, role-based access, comment threads, review workflows, and the full authoring experience. Obsidian and Claude plugin users migrate here for team use.

**Execution connectors third.** SDD-validated stories sync downstream into execution tooling (Jira, Gherkin export, delivery pipeline integration). These are adapters, not the product. The connector is always the last mile.

---

## Framework Identity and Public Presence

The story graph model needs a name before it needs a product. A named framework is owned. An unnamed methodology is just a practice someone else will eventually name and claim.

The intellectual moat is not the code. It is being the person who articulated the idea in public, specifically, before anyone else did.

---

### The Name

**Story Graph Integrity** — the practice of validating that a product's narrative model is internally coherent: all scenes are reachable, all preconditions are satisfiable, all contradictions are resolved, and all world changes are traceable through the graph.

The name owns two things simultaneously. *Story graph* is the artifact — a directed graph of narrative nodes connected by causal and semantic relationships. *Integrity* is the test — not "does the feature work" but "does the product model hold together." These are different questions. No existing methodology names the second one.

Tagline: **"If you can't tell a coherent story about how your product works, the spec has a gap."**

Supporting term: **story graph harness** — the validation pipeline that enforces integrity. Used when the emphasis is on the tooling rather than the methodology.

---

### The Public Presence Strategy

The goal is not awareness. The goal is citation. Write the pieces that get quoted when someone else tries to articulate what is wrong with flat backlogs. Be the reference, not the summary.

Distribution: LinkedIn for reach within product and engineering leadership. Substack for depth and permanent URL. Cross-post everything. LinkedIn posts drive readers to Substack for the full argument.

Pace: one piece every two to three weeks. Quality over frequency. Each piece must make a single, sharp, defensible claim — not a listicle, not a framework overview, not a thought leadership paragraph. A claim you could be wrong about, and are prepared to defend.

---

### The Writing Plan

**Piece 1 — The Flat Backlog Problem**

Working title: *"Your backlog is a list. Lists cannot have integrity."*

The argument: a flat list of tickets describes work to be done. It cannot describe whether that work is coherent — whether the features it contains can be assembled into a product that makes sense. A ticket can be well-written and still contradict another ticket. A sprint can be fully delivered and still leave the product in a state no character can navigate. The backlog has no topology. It cannot tell you whether the story holds together because it was never a story.

Opening move: describe a realistic sprint that shipped everything and still broke the user journey — not because of bugs, but because two well-written tickets made incompatible assumptions about the world. Neither ticket was wrong. The product was wrong.

Closing claim: product integrity is a property of the graph, not the list. You cannot test it at the ticket level. You need a model with edges.

Target: product managers and engineering leads who have experienced this failure and don't have a name for it.

---

**Piece 2 — What a Story Graph Actually Is**

Working title: *"The spec artifact nobody built: a product model with edges."*

The argument: existing spec artifacts — PRDs, user stories, acceptance criteria — describe nodes. They do not describe edges. A user story says what happens. It does not say what must be true before it can happen, what changes about the world after it happens, or what other stories it contradicts. These relationships are real — every PM knows them implicitly — but they are never written down. The consequence: every handoff reconstructs them from memory, and every reconstruction introduces drift.

The story graph is the artifact that captures the edges. Characters, locations, objects, scenes, stories — these are the nodes. Follows-from, leads-to, contradicts, foreshadows — these are the edges. The graph is not a new layer of process. It is the structure that was always implicit in the spec, made explicit.

Concrete demonstration: take a two-sentence user story ("As a returning student, I want to see job matches so that I can identify next steps") and show the full graph node that replaces it. Character with backstory. Location with system state. Scene with preconditions, expected outcomes, adversarial cases, and world change. The same information, but now machine-readable, integrity-checkable, and reviewer-readable without a meeting.

Closing claim: the PRD was never the spec. The story was. We just stopped writing it down.

---

**Piece 3 — What Integrity Testing Means for a Product**

Working title: *"You unit-test your code. Why don't you integrity-test your product?"*

The argument: software teams test whether features work. Nobody tests whether the product is coherent. These are different questions. A scene can pass every acceptance criterion and still be unreachable — no valid entry point leads to it. A feature can be fully implemented and still contradict an adjacent feature's assumption about the world. A rule can be documented and still be violated by three scenes that nobody cross-referenced.

These are not implementation bugs. They are specification defects. They exist in the spec before a line of code is written. Integrity testing is what catches them.

Name the four passes: structural (does the node conform to schema), reference (do all links resolve), semantic graph (are preconditions satisfiable, are contradictions resolved, is coverage complete), LLM reasoning (does the prose cohere with the structure). The first three are deterministic. The fourth is bounded. None of them require running the software.

The key distinction: "does this feature work" is a question tests answer. "Does this product make sense" is a question the graph answers. You need both. Most teams only have the first.

Closing claim: a product with no unresolved contradictions, no unreachable scenes, and no uncovered adversarial cases is a product someone actually designed. Most shipped products are not this. Story Graph Integrity makes the gap visible before it reaches users.

---

**Piece 4 — The Story Graph as the Contract for AI-Generated Code**

Working title: *"The prompt is not the spec. The graph is."*

The argument: AI code generation has a specification problem. The current practice is to describe a feature in natural language and ask the model to build it. The model builds something. A human reviews it. The result depends entirely on how well the description was written, which is to say: it depends on the quality of the spec, which is the part nobody fixed.

A validated story graph changes the prompt. Instead of "build a profile completion feature," the instruction is: "implement this scene such that all preconditions are satisfiable from the declared upstream world change, all expected outcomes pass at the declared threshold, and the downstream scene's preconditions remain satisfiable after your implementation." The graph does not describe what success looks like in prose. It declares it as testable invariants.

The harness runs after generation. It produces an eval_result. If it fails, the agent revises against specific failing outcomes, not against a human's vague sense that something is off. The loop from story to code to validation back to story is closed. Every step is traceable to a node.

This is not a current capability. It is where the architecture points. The file format, the JSON front matter, the determinism boundary, the multi-pass validation — every decision in this roadmap was made to make this possible.

Closing claim: the story graph is not a better PRD. It is a new kind of artifact — one that can be consumed by both humans and AI, that enforces its own integrity, and that makes the jump from "here is what we want" to "here is whether what we built matches it" traceable for the first time.

---

### The Buyer

Pain statement that opens the door: **"Your backlog is a list. Your product is a graph. Nobody is testing the difference."**

The buyer is a VP Engineering or Head of Product at a Series B to pre-IPO SaaS company. Engineering org is 50–200 people. The product has been growing faster than anyone's ability to reason about it.

What is true of this buyer:

- PMs are writing stories in Jira. Nobody is validating the model underneath them. Stories are well-formed tickets, not coherent product specifications.
- The VP Eng is being asked to report on product health. They have no coherent way to do it. They can report on velocity, coverage, incidents, and cycle time. They cannot report on whether the product makes sense as a system.
- Test coverage has grown alongside the product but it tests features in isolation. Nobody is testing whether the features assemble into coherent user journeys. Regressions surface as user complaints, not test failures.
- They have budget. They can move in weeks, not quarters. The problem is real, the cost is visible, and there is a named person who owns it.

Why this is a genuine edge: this is not a hypothesized buyer. This is a person you have been. You have reported on product health without coherent tooling. You have managed PMs writing stories that nobody validated at the model level. You have been the person who discovered a product incoherence in production that was a design defect from the beginning. The buyer's pain is your prior experience. That is not a positioning statement — it is a genuine informational advantage.

The coherent position: a one-person product studio where the story graph methodology is both the operating system and the first product. The methodology is how you work. The product is what you are building with it. Every article published, every constellation committed, every schema versioned is simultaneously a demonstration of the methodology and development of the product. The work is the proof.

---

### Deliverables

| Deliverable | Purpose | Target |
|---|---|---|
| Framework name: **Story Graph Integrity** | Owned, referenceable, citable | Before first article publishes |
| Tagline: *"If you can't tell a coherent story..."* | Consistent anchor across all posts | Before first article publishes |
| Piece 1: Flat Backlog Problem | Claim-staking: name the failure mode | LinkedIn + Substack |
| Piece 2: What a Story Graph Is | Claim-staking: name the artifact | LinkedIn + Substack |
| Piece 3: Integrity Testing for Products | Claim-staking: name the methodology | LinkedIn + Substack |
| Piece 4: Story Graph as AI Contract | Forward-staking: the destination | LinkedIn + Substack |
| GitHub repository (public) | Permanent URL; readable schema; forkable | After Piece 2 publishes |
| `nsm/meta.*.yaml` files as public schema | The framework is the schema, not a blog post | Alongside GitHub repo |

The GitHub repository is the reference implementation. The articles drive readers to it. The schema files are the primary artifact — they are what gets cited, forked, and argued with. A blog post disappears. A schema with a version number and a commit history does not.

---

## Near-Term Goals

### 1. Naming and Brand Architecture

The system has three surfaces that need coherent names before going public:

- **The methodology** — the intellectual framework. Already named: **Story Graph Integrity**. This is what the articles stake. It is the thing you own before the product exists.
- **The harness** — the validation pipeline. Already named: **the Story Graph Harness** (or **Story Complete Harness**). This is the technical artifact — the CLI, the passes, the genre profiles, the assertion runner.
- **The product** — the full authoring and validation experience: author a constellation, run the harness, export the outputs. This needs a name.

**Candidate product names:**

| Name | Rationale |
|---|---|
| **Story Complete** | Already in use as the project name. Clean. The methodology and the product share the brand. Risk: too literal, sounds like a graphing tool. |
| **Constella** | References constellation — the unit of the design system. Short, memorable, domain-agnostic. |
| **Storyform** | Form as in structure — the form a story takes when it's been made structural and validated. Captures both narrative and rigor. |
| **Groundwork** | The design ground truth before implementation. But loses the narrative framing. |

Decision needed: pick one. The name appears in articles, the GitHub repo URL, and the Obsidian plugin listing. It should be chosen before the first article publishes.

**The three-surface offering:**

```
[Author]         →     [Validate]       →     [Export]
Claude plugin         Story Complete Harness      Stakeholder summary
Obsidian plugin       Genre-aware passes      Architecture brief
Standalone app        Layer 1/2/3 checks      UI design brief
                      Constellation fixtures  Jira tickets
                                              Gherkin tests
```

The product is not a linter. It is not a documentation tool. It is the authoring and validation layer that sits between a product idea and its implementation — and the export layer that makes the validated model consumable by every downstream discipline.

**The governance assistant persona:**

The spec graph is the infrastructure. The conversational interface that reviewers and authors interact with is the product surface. A named persona builds trust in ways that a tool name does not — Anyshift's testimonials reference "Annie" rather than "the versioned resource graph." The governance assistant that surfaces authoring prompts, Pass 4 review, and failure classification through the Claude plugin deserves a name before that plugin ships.

The name should reference authoring or narrative, not governance or validation. Reviewers interact with a collaborator, not a compliance officer. Naming decision needed alongside the product name above; add to the deliverables table when decided.

**Open source strategy:**

Open source the schema and harness; sell the authoring experience and team collaboration.

- `nsm/meta.*.yaml` files: public, versioned, forkable. The schema is the methodology. It gets cited.
- Validation CLI: open source. The harness validates the open schema. Anyone can run it.
- Authoring experience (Claude plugin, Obsidian plugin, standalone app): the product. Team features, role-based access, stakeholder views, constellation management.
- Consulting wedge: "I will run Story Graph Integrity on your product spec and show you what's broken." This is the enterprise entry point for the buyer already defined.

---

### 2. Product Design as the Primary Genre

The `product-spec` genre profile is the flagship. Every other genre is a proof of domain-agnosticism. The product design genre is the one that gets the integration work, the documentation, and the examples.

**The near-term integration vision:** a validated product-spec constellation becomes the input to three downstream disciplines simultaneously:

**Architecture design:**

The story graph already encodes bounded contexts (objects), event flows (follows_from chains), domain events (world_change outcomes), NFR contracts (rules), and service ownership (owned_by fields). A validated constellation can generate an architecture brief:
- Objects → service or bounded context candidates
- Follows_from chains with world_change → event flow diagrams
- Rules → NFR contract inputs (latency SLAs, privacy boundaries, structural integrity)
- Character gates → access control / feature flag requirements
- Connections.depends_on → dependency graph

**UI design:**

The story graph already encodes everything a UI designer needs:
- Character state at scene entry → emotional design brief (what is the character feeling when they see this screen?)
- Expected outcomes → success states (what does done look like?)
- When it goes wrong → error states and empty states (what does the system show when the outcome doesn't occur?)
- Location atmosphere prose → visual design brief (what is the UX register of this context?)
- Emotional arc beats → micro-copy brief (what does the copy at each transition need to do emotionally?)

**The output artifacts** from a validated product-spec constellation:

| Artifact | Produced from | Consumer |
|---|---|---|
| Stakeholder narrative summary | Story + scene prose | PM, exec, customer |
| Architecture brief | Objects, follows_from, rules, owned_by | Engineering lead |
| UI design brief | Character states, expected outcomes, location atmosphere, emotional arc | Designer |
| Jira epic/story structure | Story → scene → expected outcomes | Delivery team |
| Gherkin test suite | Scene preconditions → Given, interaction → When, outcomes → Then | QA |
| `eval_result` record | Validation run output | Audit trail |

Each of these is a Phase 6 connector. The product design genre is the one that exercises all of them. It is the genre that proves the product is not a specification tool — it is a design coordination layer.

**Priority:** Author the architecture brief and UI design brief output connectors before any other genre-specific integration work. These are the two that create the "build the right thing faster" value proposition.

---

### 3. Scale and Genre Testing Program

Running the harness only against Three Pigs (small, fantasy) and Career Compass (medium, product-spec) is insufficient to validate the genre profile system, the coherence model, or the scale claims. We need constellations at multiple sizes and across multiple genre profiles before the methodology is publishable as a framework.

**Required test constellations:**

| Constellation | Genre | Scale | What it validates |
|---|---|---|---|
| `three-little-pigs` | episodic-comedy (currently product-spec) | Small (6 scenes) | Cross-story suppression, outcome asymmetry ✅ exists |
| `career-compass` | product-spec | Medium (8–12 scenes) | Full validation pipeline, emotional arc ✅ exists |
| `oss-product-brief` | product-spec | Small (3–5 scenes) | Minimal viable product-spec constellation |
| `curse-of-strahd` | game-campaign | Large (30+ scenes, 3+ arcs) | Arc-level coherence, scoped overlay, scale ceiling |
| `legal-nda` | legal-contract | Small (4–6 clauses as scenes) | Contradicts-as-warning, breach scene requirement |
| `clinical-triage` | clinical-pathway | Medium (8–10 scenes) | branching_outcomes_required, contraindication as contradicts |
| `curriculum-unit` | serialized-drama | Small (5–7 scenes) | prerequisite chains, serialized character development |

**Scale tiers to validate explicitly:**

- **Micro** (1–3 stories, ≤8 scenes): harness runs in <1 second; authoring time <2 hours
- **Small** (3–6 stories, 8–20 scenes): harness runs in <5 seconds; authoring time <1 day
- **Medium** (6–15 stories, 20–50 scenes): harness runs in <30 seconds; arc grouping optional
- **Large** (15+ stories, 50+ scenes): arc grouping required; harness runtime is a design constraint

The Curse of Strahd constellation is the explicit large-scale stress test. It has branching arc structure, antagonist characters with their own arc, secrets (scoped overlay), and enough scenes to surface the O(n²) coherence checking concern documented in `meta.scalability-constraints.yaml`.

**Testing priority:** `oss-product-brief` first (validates the minimal path; low cost), `legal-nda` second (validates the contradicts-as-warning genre rule in a real domain), `clinical-triage` third (validates branching_outcomes_required with real clinical logic).

---

### 4. Architecture and UI Design Skill Integration

This is the highest-leverage near-term integration. A validated product-spec constellation already contains the information that architecture and UI design decisions are made from. Making that information consumable by downstream skills closes the loop between product specification and implementation.

**Architecture skill integration (Phase 3 / Phase 6):**

The architecture brief output is a reasoning module: `module.architecture-brief`. Input: the full validated constellation. Output: a structured brief containing service/bounded context candidates (from objects), event flow sketch (from follows_from + world_change chains), NFR contract list (from rules), and dependency graph (from connections.depends_on).

This is not code generation. It is design input. The brief is reviewed by an engineering lead before any architectural decision is made. The module generates the brief; the human makes the decision.

**UI design skill integration (Phase 3 / Phase 6):**

The UI design brief output is a reasoning module: `module.ui-brief`. Input: a specific scene + its character node + its location node + the story's emotional_arc. Output: a structured brief containing the emotional design brief (character_state entering this scene), the success state (expected outcomes), the error/empty states (When It Goes Wrong cases), the visual register (location atmosphere), and the micro-copy brief (emotional arc beat at this scene).

This brief is the handoff artifact from the story graph to a design tool (Figma, etc.). It replaces the design brief that would otherwise be written from memory by a PM who has read the PRD. The scene is the PRD. The brief is generated from it.

**Implementation path:**

Both modules are Phase 3 reasoning modules registered in `nsm/meta.reasoning-modules.yaml`. They run on demand (not as part of the automated validation pipeline — they are authoring outputs, not integrity checks). The output format is markdown, designed to be pasted into Figma, a Confluence page, or a GitHub issue.

The Claude plugin is the natural delivery surface: "Generate architecture brief for career-compass constellation" runs `module.architecture-brief` conversationally and returns the brief in the Claude interface. No file system required.

---

### 5. Governance Definition of Done

The spec graph externalizes PM and architect expertise that currently lives in individual heads. A senior PM or architect should not be required to narrate the dependency structure verbally for a new contributor to navigate it. The definition of done for the governance system's own fitness:

> **A new contributor can follow any precondition chain, identify its satisfying world_change, and understand the character's state at each scene without asking a human.**

This is testable. After any new constellation is published, select a scene a first-time reader might arrive at without prior context. Verify that all referenced nodes, character states, and precondition sources are resolvable within two connection hops using only the node files. If they are not, the spec has a gap — not the reviewer.

Add this check to the graph integrity check session task in CLAUDE.md. It is not an automated pass — it is a human readability gate that runs on every new constellation before it is considered authoritative.

---

### 6. Narrative Integrity Framework

**What it is:** A set of schema extensions and Pass 3 integrity rules derived
from four narrative theory frameworks — Greimas, Propp, Dramatica, and Genette
— applied as deterministic structural checks on the spec graph. Each framework
governs one specific relationship between node types.

**Why it matters:** The existing validation pipeline (Passes 1–3) enforces
structural correctness and INVEST/SPIDR quality. It does not enforce
*semantic coherence* — whether the stories, rules, and locations form a
coherent system. A constellation can be structurally valid and still contain
NFRs that silently shift from constraints to features across stories, product
signals with no explanation paired to them, or scene transitions that leave
acquisition locations without asserting value was delivered. The narrative
integrity framework catches these as deterministic structural violations,
not as Pass 4 prose review findings.

**The four checks and what they catch:**

| Framework | Relationship governed | What it catches |
|---|---|---|
| **Greimas** | Rule across stories | An NFR that functions as Opponent in one story and Helper in another without a recorded design reason — the constraint silently became a feature |
| **Propp** | Story sequence + Location transitions | Story journeys that invert narrative order; product scenes that exit an acquisition location without asserting value delivery |
| **Dramatica** | Signal × Reaction pairs | A product scene that delivers a score, ranking, or recommendation with no explanation scene paired to it in the same story |
| **Genette** | Scene × Object knowledge | A scene that references an outcome the object does not declare visible — the scene knows more than its declared dependency exposes |

**Genre scoping:** These rules are not uniform across constellation genres.
Propp's folk-narrative spine applies to narrative constellations (Three Pigs)
as a strict sequencing constraint. For product constellations (Career Compass,
Plausible Analytics), Propp's intent is expressed differently: acquisition
locations must assert value delivery via blocking outcomes, not via navigation
direction constraints. This genre-scoped application is the first instance of
the full genre profile system (Near-Term Goal 3) becoming structurally operative
in the validation pipeline. Introducing it here proves the scoping mechanism
before it is applied to the larger genre profile set.

**Schema additions (v1.3):**
- `actant_roles` on rule nodes — declares Helper/Opponent/Sender role per object
- `spine_function` on location nodes — declares Proppian narrative stage
- `outcome_type` on `world_change` entries — classifies outcomes as signal, explanation, state-change, or verification
- `exposes` on object nodes — declares which outcomes are visible to downstream scenes

**New Pass 3 rules (7):**
- `greimas.undeclared-actant-role` — warn
- `greimas.opponent-without-mitigation` — warn
- `propp.sequence-violation` — block (story-level spine order)
- `propp.location-transition-violation` — warn (narrative constellations only)
- `propp.acquisition-outcome-required` — warn (product constellations only)
- `cov.signal-reaction-symmetry` — warn
- `genette.focalization-violation` — warn

**Test corpus:** 7 new fixtures extend the deterministic corpus from 25 to 32.

**Deferred items:**
- `dramatica.character-object-eligibility` — whether a character has the
  Ability and Motivation to exercise an object — deferred to Phase 2 when
  character attribute typing enables deterministic checking
- n8n automation loop — triggering these checks on object/eval node changes
  via webhook — deferred to Phase 3; all seven checks run correctly in the
  pre-PR gate without it

**Implementation plan:** `docs/NARRATIVE-FRAMEWORK-PLAN.md`

**Prerequisite for B3b and B3c:** A `constellation_genre` field or
tag-derived genre classification must be introduced before the genre-scoped
Propp rules can be merged. This is the concrete first step toward the full
genre profile system and should be treated as a Phase 1 schema addition.

---

## Proof of Concept Domains

Story Complete is domain-agnostic. Validating this claim requires constellations in multiple domains before distribution tooling is built. Short-term and medium-term POC targets:

**Short-term POCs (current phase):**
- `three-little-pigs` — Children's story. Validates: multi-character scenes, world rules as physics, three-variant `contrasts_with` cluster. ✅ Complete.
- `oss-product-brief` — Small open source product brief. Validates: the SDD stack in a software product context without enterprise complexity.

**Medium-term POCs:**
- `curse-of-strahd` — D&D campaign. Validates: large-scale constellation, antagonist characters, branching arc structure, secrets/scoped content overlay (players vs. DM view).
- `enterprise-content-model` — Enterprise product modelling. Validates: team-scale collaboration, stakeholder-specific views, Jira connector requirements.

**Long-term POCs (domain expansion):**
- `clinical-care-pathway` — Healthcare protocol. Validates: diagnosis as precondition to treatment, contraindication as `contradicts` edge, discharge criteria as terminal node cluster. Tests whether the harness catches pathways that are internally incoherent before they touch a patient.
- `curriculum-design` — Learning objectives as stories. Validates: prerequisite chains as `follows_from` edges, reachability failures (calculus before algebra), coverage gaps (objectives no lesson connects to). The graph is the curriculum audit.
- `organizational-process` — Business process modelling. Validates: approvals and handoffs as scenes, exception paths as adversarial cases, process nodes nobody can reach as orphaned design defects. Runs the harness in the strategy room, not just the sprint.
- `public-policy` — Government service delivery. Validates: citizen eligibility journeys, policy contradictions (two stories making incompatible eligibility claims), service deserts (populations with no reachable path to any benefit), procedural loops with no terminal success state.

---

## What Else Could the Story Graph Model?

The SDD node structure — actors in contexts, interacting with capabilities, under rules, producing world changes — is not a software concept. It is a universal modeling primitive. Any system that can be described as *who does what, where, under what constraints, with what consequences* is a candidate for a story graph.

The question is not whether the schema fits. The question is whether making the graph explicit and validated produces value that the current way of working does not. In every domain below, the answer appears to be yes: ambiguity is expensive, contradictions are costly, and the existing artefacts (contracts, codes, zoning maps, design documents) are not connected to each other in a way that makes gaps visible.

### Product Design

Characters: designer, user researcher, engineering lead, design system owner.
Locations: design phases — discovery, concept, prototype, validation, handoff.
Objects: components, design tokens, interaction patterns, accessibility standards.
Scenes: design critique, usability test session, handoff review, design system contribution.
Rules: brand guidelines, WCAG compliance thresholds, platform constraints.

The graph surfaces what traditional design documentation hides: which components are shared across which user journeys, which accessibility rules are exercised by which interaction patterns, and where a design decision in one scene contradicts an assumption in another.

### Legal Contracts

Characters: parties to the contract, counsel, regulator, arbitrator.
Locations: contract states — negotiation, executed, in-performance, disputed, terminated.
Objects: clauses, obligations, rights, representations, deliverables, remedies.
Scenes: contract execution, obligation trigger, breach event, cure period, dispute resolution.
Rules: governing law, jurisdiction, statute of limitations, force majeure conditions.

A contract as a graph makes obligations traceable: which clause creates which obligation, which breach of which obligation triggers which remedy, which rule governs which dispute. The `contradicts` connection becomes a legal risk detector — clauses that cannot both be true are spec conflicts, not just ambiguities.

### Corporate Compliance Audits

Characters: auditor, compliance officer, control owner, regulator, executive sponsor.
Locations: audit phases — scoping, fieldwork, finding review, remediation, sign-off.
Objects: controls, policies, evidence packages, findings, remediation plans.
Scenes: control test execution, finding documentation, management response, remediation verification.
Rules: regulatory requirements (SOX, GDPR, ISO 27001), internal policy thresholds.

The graph makes compliance coverage deterministic: which controls map to which regulatory requirements, which findings have no remediation scene authored yet, which rules are referenced by no control (orphaned requirements). The integrity checker runs compliance gap analysis without a consultant.

### City Planning and Zoning

Characters: developer, resident, city planner, council member, environmental reviewer, neighbour.
Locations: planning stages — pre-application, public notice, hearing, decision, appeal.
Objects: permits, zoning variances, development proposals, environmental assessments.
Scenes: permit application, public hearing, council vote, variance approval, appeal filing.
Rules: building codes, setback requirements, height limits, land-use restrictions, heritage overlays.

Zoning law is already a graph — every parcel is subject to a set of rules that interact. The story graph makes that interaction explicit and queryable: which rules apply to this parcel, which scenes (approval processes) are required before which world changes (development rights) are unlocked, and which proposed development contradicts an existing zoning rule.

### Clinical Care Pathways

Characters: patient, clinician, specialist, care coordinator.
Locations: care stages — triage, diagnosis, treatment, monitoring, discharge.
Objects: diagnostic protocols, treatment plans, medications, contraindications.
Scenes: initial assessment, diagnosis confirmation, treatment initiation, adverse event response, discharge.
Rules: clinical guidelines, contraindication thresholds, escalation criteria.

A diagnosis scene is a precondition to a treatment scene. A contraindication is a `contradicts` edge between two treatment stories. Missing discharge criteria are gaps in the terminal node cluster. The harness validates whether the pathway is internally coherent before it ever reaches a patient. An orphaned treatment node — one no diagnostic path leads to — is not a missing test. It is a care pathway that cannot be triggered.

### Curriculum Design

Characters: student, instructor, curriculum designer, assessment writer.
Locations: learning stages — introduction, practice, assessment, mastery.
Objects: learning objectives, lessons, assessments, prerequisites.
Scenes: concept introduction, guided practice, formative assessment, remediation, mastery demonstration.
Rules: prerequisite dependencies, cognitive load limits, assessment validity standards.

Learning objectives are stories: "As a student, I can solve quadratic equations so that I can model projectile motion." Prerequisites are `follows_from` edges. A curriculum with a reachability failure — calculus required before algebra is taught — is a design defect, not a sequencing preference. Coverage gaps appear as learning objectives that no lesson scene connects to. The graph is the curriculum audit.

### Organizational Process Design

Characters: requester, approver, process owner, exception handler, auditor.
Locations: process stages — initiation, review, approval, execution, closure.
Objects: forms, approvals, escalation paths, exception protocols, audit trails.
Scenes: request submission, manager review, exception trigger, escalation, final approval.
Rules: approval authority thresholds, turnaround SLAs, audit requirements.

A process node that nobody can reach is an orphaned design defect — a step that exists in the documentation but has no inbound path from any valid process start. An approval step that preconditions itself is a cycle. Exception handling with no terminal success state is a process that can trap people indefinitely. The harness runs in the strategy room.

### Public Policy and Citizen Services

Characters: citizen, caseworker, eligibility officer, appeals adjudicator, regulator.
Locations: service stages — awareness, application, assessment, determination, appeal.
Objects: benefits, eligibility criteria, application forms, determination notices, appeal rights.
Scenes: eligibility check, application submission, assessment review, determination, appeal filing.
Rules: eligibility thresholds, processing time limits, appeal windows, benefit interaction rules.

Policy contradictions — two stories making incompatible eligibility claims — are graph failures. Service deserts — entire populations with no reachable path to any benefit — are coverage gaps. Procedural loops with no terminal success state are cycles the graph detects. The harness makes policy coherence testable without waiting for a citizen to discover the gap.

---

## Deterministic Visualized Graphs

A deterministic graph layout is one where the same structure always produces the same visual output. This is not a cosmetic preference — it is a communication guarantee.

In all four domains above (and in software product design), the visualized graph is itself a deliverable. A legal team reviewing a contract constellation, a city council reviewing a development proposal, a compliance officer reviewing control coverage — all of them need a graph they can read consistently across sessions, share with colleagues, and annotate without the layout shifting under them.

The design principle: **the graph renders from the structure, not from force-directed physics.** Causal chains (`follows_from`) flow left to right. Parallel paths (`runs_parallel_to`) are vertically aligned. Contradictions (`contradicts`) are rendered in a distinct visual register. Node prominence weights visual size. The same constellation viewed on two different machines produces the same layout.

**Chronological layout** is the primary axis for story and scene graphs. The horizontal axis is time — earlier scenes on the left, later scenes on the right, determined by `follows_from` depth from the root. The vertical axis is populated by character or domain grouping. This gives every constellation a natural swimlane layout: the reader scans left to right to follow the causal chain, and top to bottom to compare parallel journeys happening at the same narrative moment. A user who has never seen the constellation before can orient immediately — the layout teaches the structure without a legend.

This is not achievable with force-directed layouts. It is the reason deterministic rendering is a first-class requirement and not a cosmetic choice.

This is a Phase 4 / Phase 5 design constraint, not an implementation detail. It must be treated as a first-class requirement of the graph visualisation layer.

---

## Competitive Landscape and Timing

The SDD category is forming now. Three well-resourced actors are approaching the same unclaimed position from adjacent angles. The window to establish Story Complete as the canonical spec-graph format is measured in months, not years.

### Actors to Watch

**GitHub Spec-Kit (Microsoft)** — 71k stars, open source, CLI-first. Flat markdown specs today; no typed edges, no graph integrity, no narrative ontology. If the team adds typed edges and an integrity checker, Microsoft's distribution closes the gap overnight. Watch for: any mention of "graph" or "typed connections" in the Spec-Kit changelog.

**Kiro (AWS)** — Spec-driven IDE with "spec correctness testing" (property-based tests from spec prose). Three flat markdown files today; no graph. AWS IDE distribution is formidable. The pricing controversy (early 2026) is a near-term weakness, not a long-term constraint. Watch for: graph layer, narrative vocabulary additions, or a PM-audience pivot.

**Tessl (Series A)** — Most ambitious vision in the category: "humans write specs, AI writes all code." Specs are documents today; no graph. Best-funded pure-play SDD actor. Watch for: Series B announcement, which typically precedes a major product expansion.

**Jira Product Discovery + Atlassian Teamwork Graph** — Atlassian has PM mindshare, Jira integration network, and Rovo AI. Generic typed links exist ("blocks," "relates to"); no spec-graph semantics. Watch for: any announcement of "narrative traceability" or "spec-level dependency types" in Product Discovery.

**Narrative Driven Development (narrativedriven.org)** — Closest conceptual competitor targeting product teams. Hierarchy-based, not graph-based; no typed edges; Miro-dependent. Lower threat, higher conversion opportunity — NDD practitioners are the warmest possible Story Complete audience.

### Response Strategy by Phase

| Threat | Response | Phase |
|---|---|---|
| Spec-Kit adds typed edges | CI/CD integration already shipped; Story Complete has world rules + eval fixtures they don't | 3 |
| Kiro adds graph layer | Obsidian plugin + Claude plugin already in users' hands | 2 |
| Tessl announces graph spec format | Category definition article already public; typed-edge claim already staked | 2 |
| Jira adds spec-graph semantics | Execution connector already published; Story Complete positioned as upstream of Jira, not competitive | 6 |
| NDD tooling matures | Offer NDD-to-SDD migration path; NDD practitioners already understand the value prop | 4 |

### The Timing Constraint

Story Complete needs one public, working distribution artifact before any of these actors adds graph semantics to their product. That artifact is the **Obsidian plugin** (Phase 2) with graph view and node templates — the visualiser is both the adoption lever and the competitive signal. The **validation CLI + GitHub Actions** (Phase 3) is the follow-on that makes the integrity checker drop into developer workflows in under five minutes, responding to Spec-Kit. The Obsidian plugin is the competitive response to Kiro; the Claude plugin stakes the category claim.

---

## Roadmap Phases

### Phase 0 — Foundation `[complete]`
*SDD system design and reference implementation for Career Compass.*

- [x] SDD node type schema (`nsm/meta.schema.yaml`)
- [x] Connection type taxonomy (`nsm/meta.connection-types.yaml`)
- [x] Folder structure as ontology (`app/{characters,locations,objects,scenes,stories,rules}`)
- [x] CLAUDE.md with SDD-native session tasks
- [x] Legacy Story Complete nodes preserved in `app/legacy/` and `nsm/legacy/`
- [x] JSON front matter format (all example nodes converted)
- [x] Variable interpolation syntax and resolution specification (`nsm/meta.variable-injection.yaml`)
- [x] Example constellation: Career Compass (character, location, object, 2 scenes, story, rule)

---

### Phase 0.5 — Schema v1.1 and Three Little Pigs POC `[current]`
*Multi-character support, domain-agnostic node types, and first non-software POC.*

**Schema updates (v1.0 → v1.1):**
- [x] `scene.character` renamed to `scene.primary_character`; `secondary_characters` array added
- [x] `tags` optional field on all node types (orthogonal taxonomy)
- [x] `prominence` optional field on scene (`minor` / `moderate` / `major`)
- [x] `condition` node type added (WorldState as first-class referenceable predicate)
- [x] `eval_result` node type added (immutable execution record)
- [x] `rule.category` extended with `physics` value for non-software world rules
- [x] `rule.review_frequency` extended with `on-world-change` value

**Three Little Pigs POC:**
- [x] 4 characters: first-pig, second-pig, third-pig, big-bad-wolf
- [x] 3 locations: straw-house, stick-house, brick-house
- [x] 1 object: shelter
- [x] 1 rule: structural-integrity
- [x] 3 scenes: wolf-challenges-{straw,stick,brick}-house
- [x] 1 story: three-pigs-survival

**Open before Phase 1:**
- [ ] `oss-product-brief` POC constellation (small open source product brief)
- [x] Schema v1.1.1: add `status: stub` as a valid node status — foreshadow targets that are referenced in connections but have no authored content yet. Stubs pass Pass 2 with a warning (not a block); they fail with a block only if referenced as a `follows_from` or `scenes[]` entry in an `active` story. `story.account-creation` updated from `scenes: []` workaround to explicit stub scene references.

**Deterministic regression test corpus (format specced in Phase 0.5; fixtures authored in Phase 2):**

The validation pipeline has no code yet — but the test fixtures can be authored now using the constellation format itself. Each fixture is a minimal constellation designed to exercise exactly one validation property. The Three Pigs constellation is the golden happy-path fixture. Adversarial fixtures exercise failure modes.

Corpus lives at `nsm/test/`. Each fixture directory contains the minimal node files and an `expected.yaml` declaring expected pass/fail per validation pass plus exact failure location:

```yaml
id: test.orphaned-precondition
expected_results:
  pass_1: pass
  pass_2: pass
  pass_3: fail
failures:
  - node_id: scene.unreachable
    field: preconditions[0]
    reason: "no prior scene world_change satisfies: character has completed two searches"
```

**Fixture set (Phase 2 authoring target):**

| Fixture | Property tested | Expected result |
|---|---|---|
| `test.golden-three-pigs` | Full valid constellation | All passes pass |
| `test.broken-character-ref` | Pass 2: broken character reference | Pass 2 block |
| `test.broken-location-ref` | Pass 2: broken location reference | Pass 2 block |
| `test.stub-in-foreshadows` | Pass 2: stub in foreshadows | Pass 2 warn only |
| `test.stub-in-active-scenes` | Pass 2: stub in active story scenes[] | Pass 2 block |
| `test.stub-in-draft-scenes` | Pass 2: stub in draft story scenes[] | Pass 2 warn only |
| `test.circular-follows-from` | Pass 3: circular scene chain | Pass 3 block |
| `test.orphaned-precondition` | Pass 3: unsatisfiable precondition | Pass 3 block |
| `test.object-without-scene` | Pass 3: object coverage gap | Pass 3 warn |
| `test.character-without-story` | Pass 3: character coverage gap | Pass 3 warn |
| `test.rule-without-scene` | Pass 3: rule coverage gap | Pass 3 warn |
| `test.unresolved-contradiction` | Pass 3: open contradicts edge | Pass 3 block |
| `test.schema-missing-required-field` | Pass 1: missing required header field | Pass 1 block |
| `test.schema-wrong-id-prefix` | Pass 1: id prefix mismatch | Pass 1 block |
| `test.schema-unknown-status` | Pass 1: invalid status value | Pass 1 block |

Pass 4 (LLM reasoning) is explicitly excluded from this suite — it is non-deterministic and belongs in a separate eval harness once Pass 4 is implemented in Phase 3.

---

### Phase 1 — User Story Taxonomy and Story Readiness Framework
*Formal classification of story and scene types. INVEST/SPIDR quality gates.*

**Story taxonomy registry (`nsm/meta.story-taxonomy.yaml`):**
Classifies stories and scenes by type to enable automated coverage analysis.

Story types:
- `onboarding` — first encounter with a capability
- `core-journey` — primary value delivery path
- `return-visit` — character re-engaging after initial experience
- `error-recovery` — handling of system failure or unexpected state
- `adversarial` — deliberate attempt to break expected behaviour
- `state-transition` — scene whose primary purpose is world_change propagation
- `edge-case` — boundary condition of an object's defined behaviour

Scene taxonomy applies to `## When It Goes Wrong` sub-cases:
- `empty-state` — object has no data to return
- `timeout` — object does not respond within rule threshold
- `invalid-input` — precondition satisfied but input is malformed
- `concurrent-conflict` — two parallel scenes produce conflicting world changes
- `permission-denied` — character_gate blocks access unexpectedly

**INVEST quality gate (Pass 3 extension):**
Every story is evaluated against INVEST criteria before merge:
- **I**ndependent — story can be delivered without requiring another story to ship first
- **N**egotiable — the story has explicit scope boundaries (documented in `## Where It Can Go Wrong`)
- **V**aluable — the story's `## How We Know It Worked` section names a concrete character outcome
- **E**stimable — every scene in the story has a declared `owned_by` and an object
- **S**mall — story has ≤ 8 scenes (warning above 5, blocking above 8 without documented justification)
- **T**estable — every expected outcome in every scene is stated as an observable result

INVEST violations surface as Pass 3 warnings (V, E, T) or soft blocks (I, N, S). Hard blocks require explicit PM justification recorded in the node.

**SPIDR sizing gate (spec-review Phase 2f):**
Runs after INVEST as a story-splitting signal. Three independent signals:

| Signal | Opportunity | Soft Block | Hard Block |
|---|---|---|---|
| Architecture Adjusted Complexity Units (AACU) | 2.0–3.0 | 3.0–4.5 | > 4.5 |
| Acceptance criteria count (total expected outcomes across all scenes) | 6–8 | 8–11 | > 11 |
| SPIDR dimensions triggered | 1 | 2 | 3+ |

SPIDR dimensions:
- **S**plit — can any scene be extracted as a standalone story without losing coherence?
- **P**erformance — does any scene invoke a rule with a quantitative threshold?
- **I**nterfaces — does any scene depend on an object declared `depends_on` another object?
- **D**ata — does any scene have more than 3 preconditions?
- **R**ules — does any scene reference more than 2 rules simultaneously?

Escalation logic:
- Any single Hard signal → Hard Block (forced NEEDS REVISION; not overridable)
- Two or more Soft signals simultaneously → Hard Block
- Single Soft signal → Soft Block (PM override with written justification)
- Opportunity signal only → Informational (no verdict effect)

When architecture document is absent: degrade gracefully to two-signal mode (acceptance criteria count + SPIDR only).

Hard Block output: split candidates generated in structured format with scene boundaries and handoff conditions, ready for PM to paste directly into the feature pipeline tracker.

**Determinism-enabling schema additions (v1.2):**

Two additions whose primary purpose is to push precondition satisfiability checking from semi-deterministic (LLM-matched prose) into fully deterministic (structured field lookup). These belong in Phase 1 because the validation pipeline in Phase 2 is designed around them — the data must exist before the checks can be written.

`scene.world_change` — a structured array on the scene JSON header declaring named outcomes produced by the scene. Alongside the existing prose `## World Change` section, which remains for human readability:

```json
"world_change": [
  { "outcome": "profile-saved" },
  { "outcome": "match-history-started", "closes": ["character.search_count == 0"] }
]
```

With this field present, the integrity checker can verify that a downstream scene's `{ "source": "scene.profile-completion", "outcome": "profile-saved" }` precondition is satisfiable by doing a direct field lookup — no prose analysis required. The `closes` array declares which precondition conditions are no longer satisfiable after this scene completes, enabling both forward satisfiability and backward reachability analysis.

`object.outcomes` standardisation — object nodes already declare an `outcomes` map for some constellations (onboarding has `profile-saved`, `profile-incomplete`, `profile-abandoned`). This becomes a required field on all object nodes in v1.2. With it, every first-scene precondition of the form `{ "source": "object.onboarding", "outcome": "profile-saved" }` is checkable by direct JSON field lookup. This covers the majority of story entry conditions without any prose analysis.

The sequencing:
1. `object.outcomes` standardised first (covers first-scene preconditions — the most common case)
2. `scene.world_change` array added (covers mid-journey scene-to-scene chains)
3. `condition.` nodes used for shared states that are consumed by multiple scenes (already in schema v1.1)

All three together give the Pass 3 satisfiability checker a fully deterministic path for any precondition written in the structured `{ "source": "...", "outcome": "..." }` form. Prose-only preconditions are the bounded remaining case — handled by Pass 3.5 (see Phase 2).

**`constellation.` node type (schema v1.2 addition):**

A new node type that serves as the assertion set for a named constellation. A constellation node declares which nodes belong to the constellation and what must be true about the relationships between them — claims that the generic graph checker cannot derive from the schema alone because they encode domain knowledge specific to this story.

Constellation nodes live in `app/constellations/`. Naming: `constellation.{name}.md`. One per constellation.

The JSON header contains an `assertions[]` array. Each assertion has an `id` (the claim name — used in failure reports), a `description` (human-readable statement of what is being checked), a `severity` (`blocking` or `warning`), a `type` (the assertion class), and a `claim` block whose fields depend on the type.

Six assertion types cover the full surface of Layer 2 checks:

**`all_reference`** — every node in `subjects[]` must include `target` in `field`:
```json
{
  "id": "three-pigs.all-challenge-scenes-reference-structural-rule",
  "description": "Every wolf challenge scene must declare rule.structural-integrity in rules_in_effect",
  "severity": "blocking",
  "type": "all_reference",
  "subjects": [
    "scene.wolf-challenges-straw-house",
    "scene.wolf-challenges-stick-house",
    "scene.wolf-challenges-brick-house"
  ],
  "field": "connections.rules_in_effect",
  "target": "rule.structural-integrity"
}
```

**`field_unique`** — the value of `field` must be distinct across every node in `subjects[]`:
```json
{
  "id": "three-pigs.challenge-scenes-distinct-locations",
  "description": "Each wolf challenge scene must take place at a different location",
  "severity": "blocking",
  "type": "field_unique",
  "subjects": [
    "scene.wolf-challenges-straw-house",
    "scene.wolf-challenges-stick-house",
    "scene.wolf-challenges-brick-house"
  ],
  "field": "location"
}
```

**`field_ordered`** — the resolved values of `ascending[]` field paths must be strictly increasing:
```json
{
  "id": "career-compass.latency-thresholds-ordered",
  "description": "Response latency thresholds must be in ascending order",
  "severity": "blocking",
  "type": "field_ordered",
  "ascending": [
    "rule.response-latency.thresholds.p95_target_ms",
    "rule.response-latency.thresholds.p99_target_ms",
    "rule.response-latency.thresholds.p95_escalation_ms",
    "rule.response-latency.thresholds.p99_activation_ms"
  ]
}
```

**`outcome_exists`** / **`outcome_absent`** — a named outcome must (or must not) appear in a node's `world_change[]` or `outcomes` map:
```json
{
  "id": "three-pigs.brick-house-holds",
  "description": "The brick house challenge must declare outcome brick-house-held",
  "severity": "blocking",
  "type": "outcome_exists",
  "subject": "scene.wolf-challenges-brick-house",
  "outcome": "brick-house-held"
}
```
```json
{
  "id": "three-pigs.vulnerable-houses-fail",
  "description": "Straw and stick house scenes must not declare a house-held outcome",
  "severity": "blocking",
  "type": "outcome_absent",
  "subjects": ["scene.wolf-challenges-straw-house", "scene.wolf-challenges-stick-house"],
  "outcome": "house-held"
}
```

**`mutual_exclusion`** — two nodes must not both appear in the same parent node's array field:
```json
{
  "id": "career-compass.profile-paths-mutually-exclusive",
  "description": "Full-profile and sparse-profile scenes cannot both appear in the same story",
  "severity": "blocking",
  "type": "mutual_exclusion",
  "nodes": ["scene.first-match-encounter", "scene.sparse-profile-first-match"],
  "in_field": "story.scenes"
}
```

**`complete_cluster`** — every node in `subjects[]` must reference every other node via `via`:
```json
{
  "id": "three-pigs.contrasts-with-complete-cluster",
  "description": "All three challenge scenes must form a complete contrasts_with cluster",
  "severity": "warning",
  "type": "complete_cluster",
  "subjects": [
    "scene.wolf-challenges-straw-house",
    "scene.wolf-challenges-stick-house",
    "scene.wolf-challenges-brick-house"
  ],
  "via": "connections.contrasts_with"
}
```

The `id` on each assertion is the unit of the failure report. A failing run names the assertion ID, the nodes involved, the field checked, and the actual value found. `"three-pigs.brick-house-holds FAILED: scene.wolf-challenges-brick-house.world_change[] does not contain outcome brick-house-held"` is actionable. `"world_change validation error"` is not.

Constellation nodes also carry a required `## What This Constellation Asserts` prose section documenting the domain logic behind each assertion — not just what the checker tests, but why the claim must be true for the story to make sense. This is the record of design intent that cannot be recovered from the assertion JSON alone.

**`constellation.coherence_model` — cross-story coherence declaration:**

A required field on every constellation node declaring how world_change propagates across story boundaries. Three values:

- `continuous` — world_change propagates across stories. Story B's entry conditions may be satisfied or closed by Story A's world_change. This is the default for product constellations, serialised narratives, and any domain where history accumulates (clinical care pathways, legal contracts, compliance audits). Cross-story world state checking is active.

- `episodic` — world_change resets at story boundaries. Each story's entry conditions are evaluated independently of every other story's world_change. Characters may appear in states that would be impossible in a continuous model. This is the correct model for comedic works where the reset is a genre convention: the Stooges never accumulate injuries, Basil Fawlty is always in the same financial difficulty, Looney Tunes physics reset per scene. It is also correct for tutorial sequences, game levels, and product onboarding variants where each story is deliberately self-contained. Cross-story world state checking is suppressed.

- `anthology` — stories share a setting or world rules but not characters or world state. Each story could stand alone in a different constellation. No cross-story checking of any kind. Correct for Black Mirror-style episodic works and multi-persona product constellations where personas never intersect.

The episodic model is not an absence of coherence — it is a coherence model choice. An episodic constellation with internally incoherent stories is still invalid; Layer 1 and Layer 2 checks still run within each story. What is suppressed is the cross-story world state propagation check only.

**Practical story count by coherence model:**

| Model | Practical ceiling without tooling | With tooling | Scaling mechanism |
|---|---|---|---|
| `continuous` | 5–8 stories sharing characters/objects | 25–30 stories | Arc grouping partitions the coherence surface |
| `episodic` | No practical limit | No practical limit | Each story is self-contained |
| `anthology` | No practical limit | No practical limit | Stories are independent |

For continuous constellations, complexity grows with the number of stories that share characters and objects — not with total story count. A constellation with 20 stories across 4 independent character arcs has the same coherence complexity as four 5-story constellations. Arc grouping is the mechanism for managing this: stories within an arc share coherence checking; arcs share only world rules and locations.

**New assertion type — `story_state_compatible`:**

For `continuous` constellations only. Declares that the entry conditions of a downstream story are compatible with the world_change of an upstream story sharing the same character and objects:

```json
{
  "id": "career-compass.return-visit-requires-prior-search",
  "description": "story.return-visit-job-search entry condition search_count > 0 must be satisfiable from story.job-search-journey world_change",
  "severity": "blocking",
  "type": "story_state_compatible",
  "upstream": "story.job-search-journey",
  "downstream": "story.return-visit-job-search",
  "via": "character.returning-student"
}
```

The checker verifies that at least one world_change outcome in the upstream story satisfies at least one entry condition of the downstream story for the shared character. If no compatible path exists, the downstream story is unreachable from the upstream story — a story ordering error, not a reference error.

**`constellation.genre` and `nsm/meta.genre-profiles.yaml` (schema v1.2 addition):**

The coherence model is one axis of validation behaviour. Genre is the full set. Different domains require different rule sets across every pass — not just whether world state propagates, but whether adversarial coverage is required, how contradictions are treated, how strict precondition satisfiability must be, and which scene types count as mandatory coverage.

A product specification and a clinical care pathway both use continuous coherence. They need completely different validation rules. A product spec treats a `contradicts` connection as a blocking merge error. A legal contract surfaces it as a legal risk indicator — the contradiction may be intentional ambiguity that counsel needs to resolve, but it does not block. An episodic comedy suppresses adversarial scene requirements entirely — failure is the premise of the comedy, not a coverage gap.

`constellation.genre` — a required string on every constellation node referencing a named profile in `nsm/meta.genre-profiles.yaml`.

`nsm/meta.genre-profiles.yaml` — a registry of named genre profiles. Each profile declares override rules for each validation pass: which checks are `blocking`, `warning`, or `suppressed`. Checks not overridden inherit the default (`product-spec`) behaviour.

Initial genre profiles:

```yaml
genre_profiles:

  product-spec:
    description: Software product specification. Strict continuous coherence.
    coherence_model: continuous
    checks:
      cross_story_coherence: blocking
      character_consistency_cross_story: blocking
      adversarial_scene_required: warning
      contradicts_unresolved: blocking
      precondition_satisfiability: blocking
      branching_outcomes_required: false

  episodic-comedy:
    description: >
      Comedic works where world state resets between stories. Character
      inconsistency across stories is a feature, not a defect. Failure
      is the premise; adversarial coverage is not meaningful.
    coherence_model: episodic
    checks:
      cross_story_coherence: suppressed
      character_consistency_cross_story: suppressed
      adversarial_scene_required: suppressed
      contradicts_unresolved: warning
      precondition_satisfiability: warning
      branching_outcomes_required: false

  serialized-drama:
    description: >
      Continuous narrative where character decisions have lasting
      consequences. Stricter than product-spec on character consistency.
    coherence_model: continuous
    checks:
      cross_story_coherence: blocking
      character_consistency_cross_story: blocking
      adversarial_scene_required: blocking
      contradicts_unresolved: blocking
      precondition_satisfiability: blocking
      branching_outcomes_required: false

  clinical-pathway:
    description: >
      Healthcare protocol. Every branch point requires explicit failure
      handling. Contraindications are contradicts edges. No episodic
      reset ever — patient history always accumulates.
    coherence_model: continuous
    checks:
      cross_story_coherence: blocking
      character_consistency_cross_story: blocking
      adversarial_scene_required: blocking
      contradicts_unresolved: blocking
      precondition_satisfiability: blocking
      branching_outcomes_required: true
      branching_outcomes_note: >
        Every scene with a rule threshold must declare an explicit
        outcome for when the threshold is not met.

  legal-contract:
    description: >
      Contract or compliance document. Contradictions are legal risk
      signals, not hard blockers — they may be intentional ambiguity
      requiring counsel review. Every obligation requires a breach scene.
    coherence_model: continuous
    checks:
      cross_story_coherence: blocking
      character_consistency_cross_story: blocking
      adversarial_scene_required: blocking
      contradicts_unresolved: warning
      precondition_satisfiability: blocking
      branching_outcomes_required: true

  game-campaign:
    description: >
      Tabletop or video game campaign. Continuous coherence within arcs;
      branching outcomes replace adversarial scenes; scoped content overlay
      (player vs DM/GM) is a first-class concept.
    coherence_model: continuous
    checks:
      cross_story_coherence: blocking
      character_consistency_cross_story: blocking
      adversarial_scene_required: suppressed
      contradicts_unresolved: blocking
      precondition_satisfiability: blocking
      branching_outcomes_required: true
      scoped_overlay: true
```

The genre profile is the single source of truth for what validation means in a given domain. When the validator loads a constellation, it reads `constellation.genre`, loads the corresponding profile, and applies its check overrides before running any pass. A new domain that doesn't fit an existing profile authors a new entry in `meta.genre-profiles.yaml` — the validator requires no code change.

The `coherence_model` field on the constellation node is superseded by the genre profile's `coherence_model` declaration. If both are present and conflict, the genre profile wins and the validator emits a warning. In v1.3, `coherence_model` on the constellation node will be deprecated in favour of genre profile inheritance.

**`story.decision_log` (schema v1.2 addition):**

An optional array on story nodes capturing design decisions made during authoring that are not expressible in the formal artefact structure. Each entry names the decision, the alternative that was rejected, and the reason.

```json
"decision_log": [
  {
    "decision": "scope excludes returning users with prior match history",
    "rejected_alternative": "single story covering both first-time and return states",
    "reason": "precondition chains would be unsatisfiable — world_change from first-match scene closes the first-time-user state"
  }
]
```

This is the upstream answer to the PM handoff problem: decisions are captured in the spec file at the moment they are made, not reconstructed from conversation after the fact. The Pass 3 validator surfaces stories with an empty `decision_log` as informational — not a block, but a prompt to authors who have made scope choices without recording them.

**Phase complete when:** INVEST and SPIDR checks are specified as Pass 3 extensions in `nsm/meta.schema.yaml` and demonstrated against both the Career Compass and Three Little Pigs constellations.

**Chronological roadmap coherence (schema v1.2 addition — Phase 1 spec, Phase 3 implementation):**

This is the capability that makes Story Complete a roadmap tool, not just a spec tool. The graph encodes planned product growth across increments, and the integrity checker proves that growth remains internally coherent at every increment boundary — before anything ships.

The core insight: precondition chains and world_changes already model what must be true before a scene can occur and what changes after it completes. That same mechanism, applied across milestones, proves whether a planned increment is reachable given only what has shipped before it. Defer a story from Q2 to Q3, and the checker tells you immediately whether anything in Q4 is now orphaned.

No existing roadmap tool, story mapping tool, or SDD tool does this. Avion and Jira Product Discovery can sequence stories; they cannot prove the sequence is coherent.

**Schema addition — `milestone` field:**

An optional field on story and scene nodes declaring which product increment this node targets for completion. Milestone IDs are free-form strings — teams use whatever labelling scheme fits their planning cadence (`"v1.0"`, `"2026-Q3"`, `"increment-2"`, `"phase-foundation"`).

```json
{
  "id": "story.job-search-journey",
  "type": "story",
  "milestone": "v1.0",
  ...
}
```

Nodes without a `milestone` field are considered evergreen — they have no planned delivery target and are not included in milestone-scoped coherence checks.

**Pass 3 extension — `--as-of <milestone>` flag (Phase 3 implementation):**

When a milestone is specified, Pass 3 simulates the world state as of that milestone: only nodes with `milestone <= <target>` are treated as shipped; nodes with later milestones are treated as stubs; nodes with no milestone are always included. The check then validates:

1. **Forward coherence** — every scene and story in milestone N has all preconditions satisfiable by the world_changes of nodes in milestones 1 through N. A scene whose precondition requires a world_change that ships in milestone N+1 is unreachable at milestone N: blocking violation.

2. **No orphaning** — deferring a node from milestone N to milestone N+1 does not leave any milestone N+1 or N+2 node with an unsatisfiable precondition. This is the "scope change coherence" check — it catches cascading deferrals before they cascade.

3. **Increment boundary report** — for each milestone boundary in the constellation, a summary of: what world state is produced by milestone N, what new preconditions milestone N+1 introduces, and whether all of them are satisfied. This is the roadmap coherence report — a machine-generated proof that the planned trajectory holds.

**Example output:**
```
Milestone coherence report — as of v1.0
  ✓ story.account-creation → world_change satisfies story.job-search-journey entry conditions
  ✓ scene.profile-completion → world_change satisfies scene.first-match-encounter preconditions
  ✗ story.sparse-profile-journey (milestone: v1.1) — precondition requires scene.minimal-profile-submission
    scene.minimal-profile-submission has no milestone — evergreen, always available ✓
  → v1.0 is coherent. 12 nodes active, 4 stubs, 0 orphaned preconditions.

  Milestone v1.1 delta:
  + story.sparse-profile-journey introduces 2 new preconditions
  ✓ both satisfiable by v1.0 world state
  → v1.1 is coherent given v1.0 completion.
```

This makes the roadmap a first-class SDD artefact: not a slide deck or a Jira board, but a machine-validated sequence of world states, each proven reachable from the last.



Every story declares *why it matters* in prose (`## How We Know It Worked`). That section must also become machine-readable. Two additions to the schema:

`story.success_criteria` — optional structured block declaring story-level product KPIs. Each criterion names the outcome, its measurement method, and the signal that confirms it in production:

```json
"success_criteria": [
  {
    "criterion": "character completes profile without abandonment",
    "measurement": "telemetry",
    "event": "profile.submitted",
    "condition": "event.profile_entries >= 5"
  },
  {
    "criterion": "character returns within 7 days",
    "measurement": "retention-metric",
    "metric": "d7_retention",
    "threshold": 0.40
  }
]
```

`scene.expected_outcomes[].telemetry` — optional field on each expected outcome binding it to a specific analytics event. This makes the scene's assertions observable in production, not just testable in eval:

```json
{
  "outcome": "The character can identify at least one specific, actionable next step",
  "severity": "blocking",
  "telemetry": {
    "event": "job.saved_or_applied",
    "window_minutes": 10,
    "confirms": "character took an action within the session"
  }
}
```

`nsm/meta.instrumentation-registry.yaml` — registry of all telemetry events declared across the constellation. Maps event names to their producing system, firing conditions, and which scene outcomes they confirm. The Pass 3 validator checks that every `telemetry.event` reference resolves to a registered event.

Instrumentation registry entry format:
```yaml
events:
  profile.submitted:
    fired_by: object.onboarding
    condition: user submits profile form
    properties: [profile_entries, completeness_score, target_field]
    confirms_outcomes:
      - scene.profile-completion → "object.onboarding outcome: profile-saved"
```

---

### Phase 3 — Variable Injection and Validation Pipeline
*Make cross-file consistency deterministic. Make validation runnable.*

The boundary between deterministic and non-deterministic validation is not a product decision — it is a data structure decision. Wherever a constraint is expressed as structured JSON in a node header, it can be checked without an LLM. Wherever it is expressed as prose, it cannot. The schema additions in Phase 1 (v1.2) are designed to push as much of the precondition satisfiability surface as possible into structured fields before the validator is built.

**Validation layer taxonomy:**

Three distinct layers of checks, each with different authoring cost and different failure signal:

| Layer | Scope | Determinism | Failure signal |
|---|---|---|---|
| **Layer 1 — Graph structural** | Constellation-agnostic. Schema conformance, reference resolution, coverage, cycles, variable injection. Write once, run against any constellation. | Full | "node X, field Y, broken reference Z" |
| **Layer 2 — Constellation fixture** | Constellation-specific. Named assertions declaring what must be true about *these* relationships — domain invariants the generic checker cannot derive. Lives in `constellation.` node. | Full | "assertion ID FAILED: subject, field, actual value found" |
| **Layer 3 — Domain logic** | Story-level correctness. Narrative coherence, character consistency across scenes, outcome asymmetry that depends on understanding what the story means. Requires LLM reasoning or explicit structural encoding (world_change[], outcome_exists assertions). | Auditable (Pass 4) or Full (if encoded in Layer 2 assertions) | Pass 4 reasoning output with logged context |

Layer 1 catches authoring errors. Layer 2 catches design errors — claims that are structurally valid but narratively wrong. Layer 3 catches coherence gaps — things that are both structurally valid and individually correct but don't hold together as a story.

The goal over time: maximise the surface covered by Layers 1 and 2. Every Layer 3 finding that can be expressed as a named structural claim belongs in a Layer 2 assertion. Layer 3 should handle only what genuinely cannot be encoded without natural language reasoning.

**Pass 1 — Structural (fully deterministic)**
- [ ] JSON schema validation: every node's JSON header conforms to its type schema (required fields present, values in allowed sets, types correct)
- [ ] `pass_threshold` range check: float between 0.0 and 1.0
- [ ] `eval_result` immutability: `eval_result` nodes have no edit history after initial creation (checked via git blame)
- [ ] `contradicts` resolution check: any scene with a `contradicts` connection and no `resolution_note` field is a blocking failure

**Pass 2 — Reference Resolution (fully deterministic)**
- [ ] Node ID resolution: every string ID in any `connections` block, `source` field, `preconditions[].source`, `applies_to`, `satisfied_by`, `violated_by`, `required_by` resolves to an existing file
- [ ] Outcome reference resolution: every `{ "source": "X", "outcome": "Y" }` precondition resolves — `object.X.outcomes["Y"]` exists, or `scene.X.world_change[].outcome == "Y"` exists
- [ ] `condition.` node satisfiability: every `condition.satisfied_by` entry resolves to an existing scene; every `condition.required_by` entry resolves to an existing scene
- [ ] `eval_result` orphan check: every `eval_result.scene_id` resolves to an existing scene node
- [ ] `--depth` flag (1–3): controls how many connection levels are resolved and included in validation context; progressive expansion rather than full-graph load

**Pass 3 — Semantic Graph (fully deterministic)**
- [ ] Precondition satisfiability (structured): for every scene precondition in `{ "source", "outcome" }` form, verify the outcome exists in the source node's `outcomes` or `world_change` array — no prose analysis, direct field lookup
- [ ] Precondition reachability: for every scene in a story, verify there exists an inbound `follows_from` path from the story's entry condition to this scene (graph traversal, not prose matching)
- [ ] World change closure: for every `world_change[].closes` entry, verify the named condition is a valid precondition string that appears in a downstream scene — no orphaned closure declarations
- [ ] Circular `follows_from` detection: DFS cycle check on the full follows_from graph
- [ ] Coverage checks:
  - [ ] Every `object.` node has ≥1 `scene.` in `connections.scenes`
  - [ ] Every `character.` node appears in ≥1 story
  - [ ] Every `rule.` is referenced by ≥1 scene's `rules_in_effect`
  - [ ] Every `object.` with ≥1 happy-path scene also has ≥1 adversarial scene (warning, not block)
- [ ] INVEST compliance check (from Phase 1 spec)
- [ ] SPIDR sizing signal computation (from Phase 1 spec)
- [ ] DEEP arc health checks (three deterministic checks on arc nodes; header-only, zero token cost):
  - [ ] `deep.d-stub-at-top` — warn: arc stories at position ≤2 (earliest in the delivery sequence) with `status: stub`; the most-visible stories should be the most complete
  - [ ] `deep.e-unestimateable-arc` — warn: every story in an arc lacks `world_effects`; the arc has no machine-readable definition of done
  - [ ] `deep.p-no-ordering` — warn: arc node declares no `follows_from` ordering between its constituent stories; delivery sequence is unspecified
- [x] QUS `problem-oriented` vocabulary check — structural proxy for the QUS "Problem-oriented" criterion (scenes specify *what*, not *how*):
  - [x] Pass 3 structural: lint scene prose sections and object node names against `nsm/meta.domain-vocabulary.yaml`; flag implementation-specific terms (API names, database identifiers, framework names) not present in the domain vocabulary — severity: warn; rule ID: `qus.problem-oriented-vocabulary`. This is the deterministic enforcement of the rule already stated in CLAUDE.md ("Do not reference concrete technology in any node except `nsm/meta.reasoning-modules.yaml`")
  - [ ] Pass 4 module: `module.qus-gate` criterion "problem-oriented" — qualitative check: "Does this scene specify an observable behaviour, or an implementation choice?" Registered as a planned module in `nsm/meta.reasoning-modules.yaml` before Phase 4 begins
- [ ] Reverse spec traversal (spec root cause analysis): given a defect found in implementation or QA, traverse the spec graph in reverse from the affected scene to identify the failing node. Node failure modes: missing acceptance criterion (INVEST gap), eval threshold too low to catch the defect class, NFR assertion absent for the failure condition, adversarial case not authored, dependency undeclared (INVEST D failure). Output: `spec-gap` status flag on the failing node + a structured entry logged to `meta.scalability-constraints.yaml` with defect description, failing node ID, failure mode, and remediation action. Register as reasoning module `module.spec-root-cause` for prose-described defects (Pass 4); implement as deterministic graph traversal for structured defect reports (Pass 3). This is the check that makes the governance system self-improving: the graph learns from real failures, not just authoring discipline.
- [ ] `decision_log` prompt: stories with scope-narrowing connections and empty `decision_log` surface as informational
- [ ] Cross-story coherence (`continuous` constellations only):
  - [ ] For each pair of stories sharing a character or object, verify no story's entry conditions are permanently closed by a prior story's `world_change[].closes`
  - [ ] Flag stories whose entry conditions require world state that no other story in the constellation produces (unreachable story — distinct from orphaned scene)
  - [ ] Suppress all cross-story checks when genre profile declares `cross_story_coherence: suppressed`

**Genre-aware pass execution:**
- [x] On validation start: load `constellation.genre`, resolve profile from `nsm/meta.genre-profiles.yaml`
- [x] Apply profile check overrides before running any pass — `blocking` / `warning` / `suppressed` per check
- [ ] `branching_outcomes_required: true` in genre profile activates a Pass 3 check: every scene with a rule threshold or multi-path precondition must declare ≥2 outcomes in `world_change[]` (a pass outcome and a fail/alternate outcome)
- [ ] `scoped_overlay: true` activates tag-based content filtering per `--perspective` flag (see Phase 3)
- [x] Unknown genre profile name is a blocking Pass 1 error — the validator does not fall back silently
- [ ] `--genre-report` flag: emit a table of which checks are active/suppressed for this constellation's genre before running passes

**Pass 3L2 — Constellation Fixture Assertions (fully deterministic)**

Runs after Pass 3. Loads the `constellation.` node for the constellation being validated. Executes each assertion in `assertions[]` against the live node files. Reports failures by assertion ID with the nodes, fields, and actual values involved.

Assertion type implementations:
- `all_reference`: for each subject, load its JSON header, traverse `field` path, check `target` is present in the resulting array
- `field_unique`: load `field` value from each subject; fail if any two values are equal
- `field_ordered`: resolve each field path to a numeric value; fail if the sequence is not strictly ascending
- `outcome_exists` / `outcome_absent`: load `world_change[]` or `outcomes` map from subject; check presence or absence of named outcome
- `mutual_exclusion`: scan all story nodes; fail if any story's `scenes[]` contains both listed nodes
- `complete_cluster`: for each subject, load `via` field; fail if any other subject is not present in the resulting array

- [x] Implement Pass 3L2: constellation fixture assertion runner
- [x] Author `app/constellations/constellation.career-compass.md` — assertions for Career Compass domain invariants
- [x] Author `app/constellations/constellation.three-little-pigs.md` — assertions for Three Pigs structural progression and outcome asymmetry
- [ ] Validation CLI: `--layer2` flag to run Pass 3L2 only; `--constellation` flag to target a specific constellation
- [ ] Add `app/constellations/` to Phase 0 directory structure in CLAUDE.md

Fixture authoring sequence: write the assertion, run the checker against the current constellation, confirm it passes. If it fails, either the assertion is wrong or the constellation has a gap — both are valid findings. A Layer 2 assertion that passes on authoring and then fails on a future commit is a regression: a design invariant was violated by a later change.

**Pass 3.5 — Constrained LLM for Prose Preconditions (semi-deterministic)**

The bounded remaining case after Passes 1–3: preconditions written as open prose strings (`{ "condition": "all three pigs are inside location.brick-house" }`) that cannot be resolved by field lookup.

For these, the checker runs a constrained LLM call:
- Input: the prose precondition string + the upstream scene's full `## World Change` section
- Output format: `{ "satisfiable": true/false, "reason": "one sentence", "confidence": "high/medium/low" }`
- Stability check: run twice; if results differ, flag the precondition as requiring restructuring into a `condition.` node or `{ "source", "outcome" }` form

A `confidence: low` or unstable result is not a validation failure — it is an authoring signal: this precondition is too ambiguous to check mechanically and should be made structural.

The goal of Pass 3.5 is to make the prose precondition surface visible and bounded — not to keep it indefinitely. Every prose precondition that Pass 3.5 flags is a candidate for restructuring into fully deterministic form. Over time, Pass 3.5 should shrink toward zero.

- [ ] Implement variable resolver: extract all `{{paths}}` from prose, resolve against referenced node files, fail on missing paths
- [ ] Validation CLI: run all passes, report results per node with node ID, field, failure reason
- [ ] Pass 3.5: constrained LLM satisfiability check for prose preconditions; stability detection; restructuring recommendations

**Determinism progression (implementation sequencing):**

| Step | What it unlocks | Layer | Determinism |
|---|---|---|---|
| `object.outcomes` standardised (Phase 1 v1.2) | First-scene preconditions checkable | 1 | Full |
| `scene.world_change` array added (Phase 1 v1.2) | Mid-journey scene-to-scene chains checkable | 1 | Full |
| `condition.` nodes for shared states (v1.1, done) | Complex multi-scene state flows checkable | 1 | Full |
| `constellation.genre` declared + genre profile authored | All check severities resolved from profile; no per-check manual overrides | 1 | Full |
| `constellation.` fixture node authored per constellation | Domain invariants named and executable | 2 | Full |
| `story_state_compatible` assertions authored | Cross-story entry condition compatibility checkable | 2 | Full |
| Constrained LLM for prose preconditions (Pass 3.5) | Remaining open-string conditions auditable | 1 | Semi |
| Pass 4 with logged context (Phase 3) | Narrative coherence auditable across runs | 3 | Auditable |

Build in this order. Steps 1–4 are data structure changes with no LLM cost. Pass 3.5 is the bounded fallback for prose that has not yet been made structural. Pass 4 is the reasoning layer for what genuinely requires natural language. The proportion of checks requiring an LLM decreases as the constellation matures.

**Instrumentation registry validation (Pass 3 extension):**
- [ ] Author `nsm/meta.instrumentation-registry.yaml` — event registry for Career Compass constellation
- [ ] Pass 3 check: every `telemetry.event` referenced in scene expected_outcomes resolves to a registered event
- [ ] Pass 3 check: every story `success_criteria` entry with `measurement: telemetry` references a registered event
- [ ] Pass 3 warning: expected outcomes without a `telemetry` binding are flagged as unobservable — they can be validated in eval but cannot be confirmed in production
- [ ] Pass 3 report: coverage summary — what proportion of blocking outcomes have telemetry bindings

**Graph delta analysis:**
When the constellation changes, the diff is not "new node added" — it is "new edges, modified world state, removed paths." The validation CLI should support a `--diff` mode that compares the current constellation against a prior commit and reports:
- Reachability regressions: stories that were reachable before the change and are not after
- New contradictions introduced: `contradicts` edges that did not exist in the prior state
- Downstream confidence impact: scenes whose precondition chains now pass through a modified scene
- Coverage regressions: objects or characters that had scene coverage before and do not after

This is product model regression testing. A code change that breaks a user's path through the product is a regression whether or not any individual feature test fails.

**Chronological roadmap coherence (Phase 3 implementation of Phase 1 spec):**
- [x] `--as-of <milestone>` flag: simulate world state at a given milestone; treat nodes with later milestones as stubs; treat nodes with no milestone as evergreen
- [ ] Pass 3 forward coherence check: every scene/story in milestone N has all preconditions satisfiable by world_changes of milestones 1..N
- [ ] Pass 3 orphaning check: flag any node whose precondition becomes unsatisfiable after a milestone deferral
- [ ] Milestone boundary report: for each milestone boundary, produce a machine-readable summary of world state produced, new preconditions introduced, and whether all are satisfied
- [ ] `milestone` field added to node schema (story and scene); Pass 3 warning for active stories with no `milestone` declared in a constellation that uses milestones elsewhere

**World Anvil insight — granularity parameter:**
Pass 2 reference resolution should support a `--depth` flag (1–3) controlling how many levels of connections are resolved and included in validation context. This matches the pattern identified in World Anvil's API design where progressive node expansion is more useful than always loading the full graph.

**CI/CD integration (Phase 3 extension — competitive priority):**

This is the distribution event for the validation CLI. Spec-Kit reached 71k stars because it dropped into existing developer workflows in five minutes. The CLI alone does not produce that effect; the CI integration does.

- [ ] GitHub Actions workflow: run all validation passes on PR; fail PR on any Pass 2/3 blocking violation; post structured validation report as PR comment with node ID, field, and failure reason
- [ ] Pre-commit hook (husky / git hooks): run Pass 1–2 locally before commit; block commit on blocking violations; warn on warnings
- [ ] GitLab CI template: equivalent workflow for GitLab-hosted constellations
- [ ] `--depth` flag for Pass 2 reference resolution (1–3 levels of progressive node expansion, matching the World Anvil insight above)
- [ ] `--format` flag: machine-readable JSON output for downstream tooling, in addition to human-readable report

**Convert from Gherkin (Phase 3 extension):**
- [ ] Gherkin import utility: parse `.feature` files and scaffold SDD scene nodes from Given/When/Then structure. `Given` → `preconditions`, `When` → `## The Interaction`, `Then` → `## Expected Outcomes`. Output is draft scenes for author review, not auto-merged nodes. This is the primary BDD-fatigue on-ramp.

**QUS conflict-free proactive contradiction detection (Phase 3 extension — schema v1.3 prerequisite):**

The existing `contradicts` connection blocks merge when declared (reactive). The QUS conflict-free criterion calls for proactive detection: two scenes with overlapping `world_change` outputs that set the same world-state key to incompatible values are a latent contradiction even without an explicit `contradicts` edge. Currently `world_change` is prose — fully deterministic detection requires a structured sub-format for state mutations.

- [ ] Schema v1.3: `world_change[].sets` — optional structured key-value field alongside the existing `outcome` string, declaring the specific world-state key and value this scene mutation produces
- [ ] Pass 3 check `qus.conflict-free-candidate`: when two scenes in the same constellation declare `world_change[].sets` entries with the same key and conflicting values, emit a warn unless one scene already carries a `contradicts` edge to the other — surfaces latent contradictions before they are authored as explicit edges
- [ ] This check complements (does not replace) the existing `contradicts` resolution enforcement; the goal is to catch conflicts upstream of the edge-authoring step

**Phase complete when:** the validation pipeline can be run from the command line against both constellations, produces a pass/fail report with specific failure locations including instrumentation coverage warnings, and a GitHub Actions workflow file exists that can be dropped into any constellation repository.

---

### Phase 4 — LLM Authoring Layer
*The authoring assistant. Pass 4 validation. The product becomes interactive.*

- [ ] Authoring prompts for each node type (character, location, scene, etc.)
- [ ] Implement Pass 4: LLM reasoning with injected structured context
  - [ ] Character consistency across scenes (including secondary_characters)
  - [ ] Adversarial coverage adequacy
  - [ ] Free-prose coherence against character attributes
  - [ ] INVEST/SPIDR natural language feedback for stories that fail the gate
- [ ] Story review generator: produce stakeholder summaries from story + scene files
- [ ] Contradiction resolution assistant: explain the design decision required to resolve a `contradicts` connection
- [ ] Register `module.bdd-generation` — converts a scene's `## Expected Outcomes` and `## When It Goes Wrong` sections into Given/When/Then Gherkin feature file text. Input: scene JSON header + full prose sections. Output: a `.feature` file block ready for direct use in a test runner or the Phase 6 Gherkin export connector. This is the first *output* module in the registry — it produces a consumable artifact, not an assessment. The scene structure already maps naturally: `preconditions` → `Given`, `## The Interaction` → `When`, each expected outcome → `Then`. Adversarial cases from `## When It Goes Wrong` → separate `Scenario Outline` variants. Registered as a planned module in `nsm/meta.reasoning-modules.yaml` before Phase 4 begins; complements (and is the inverse of) the Phase 3 "Convert from Gherkin" import utility.
- [ ] Register `module.qus-gate` — assesses scene prose against the QUS (Quality User Story) "problem-oriented" criterion: does the scene specify *what* must happen (observable behaviour), or *how* it happens (implementation choice)? Called after the Pass 3 `qus.problem-oriented-vocabulary` structural check surfaces a warn. Input: scene JSON header + prose. Output: PASS/WARN/FAIL with a one-sentence finding naming the specific term or phrase that constitutes an implementation leak. Registered as a planned module in `nsm/meta.reasoning-modules.yaml`.
- [ ] Register all LLM calls in `nsm/meta.reasoning-modules.yaml`

**Pass 4 audit logging:**

Pass 4 is non-deterministic by nature — the same constellation run twice can produce different reasoning output. This is not a flaw; it reflects genuine ambiguity in narrative prose. But non-determinism without auditability is noise. The mitigation is logging, not determinism.

Every Pass 4 call logs three things: the prompt template used (by module ID and `prompt_version`), the structured context injected (resolved variable values, character attributes, world rules in effect — the deterministic inputs), and the raw output. Logs are stored as `eval_result` nodes with `source: pass4-reasoning`.

Stability detection: when the same node is checked on two consecutive runs against an unchanged file, diff the outputs. Significant divergence is a signal that either the prompt is underspecified or the node's prose is genuinely ambiguous. Both are authoring signals, not infrastructure failures. Surface them as Pass 4 warnings alongside the reasoning output.

Over time, the audit log becomes a training signal: Pass 4 outputs that were confirmed correct by human review are the ground truth for improving the prompt templates. `prompt_version` on each reasoning module exists for this reason — when the prompt improves, the version increments and prior run records remain attributed to the version that produced them.

**Reasoning module patterns for the authoring layer:**
Four interaction patterns, proven in analogous authoring workflows, should be registered as modules rather than designed from scratch:

- **Capability-to-node** — given a natural language description of what a system does, produce a draft `object.` node with `## What This Does`, `## What It Does Not Do`, and a proposed `connections` block. The author edits; the module drafts.
- **Node review** — given a completed node, assess narrative coherence, character consistency across its scenes, and whether the prose contradicts any referenced node's header fields. This is the Pass 4 reasoning task made interactive.
- **Failure classification** — when an `eval_result` records a fail, take the failing expected outcomes and produce a structured root-cause classification: which scene section is the source of the gap (setup underspecified, interaction ambiguous, outcome unmeasurable), and what the author should revise.
- **Authoring plan** — before a single node is written, take a user goal and propose the scene sequence, character set, and precondition chain. The plan is the input to authoring; the graph is the output of authoring. Planning before writing prevents orphaned scenes and unsatisfiable preconditions.

**AI-inferred edge proposals:**
Many relationships between stories are implicit — developers know that Story B preconditions Story A, but they never write it down. An LLM that understands the constellation can propose connections based on shared characters, shared objects, overlapping world state, and shared prose entities. Each proposed edge is surfaced for human confirmation or rejection. The graph starts partially inferred, earns trust as proposals are validated, and becomes authoritative over time. This closes the bootstrapping problem: the first 20% of edges are the hardest to author; inferred proposals reduce that friction without replacing human judgment.

This is a Pass 4 reasoning module: `module.edge-inference`. Input: two candidate nodes. Output: proposed connection type with rationale. Human confirms, rejects, or modifies.

**Claude plugin:**
A Claude plugin is a natural distribution surface for the authoring layer — all four reasoning module patterns above are conversational by nature. The plugin surfaces the authoring assistant, Pass 4 review, and failure classification directly in Claude.ai without requiring a standalone application. This is a parallel distribution path to the Obsidian plugin, not a replacement for it. Target: Phase 4 alongside the LLM authoring items in the Obsidian plugin (Wave 3 below).

**Coding agent context format (Phase 4 extension):**

The Claude plugin is one distribution surface. Story Complete specs are structurally superior context for *any* coding agent. A single export command should produce agent-ready context without requiring the agent to understand the SDD format natively.

- [ ] `sdd-context export` command: produces a flattened, dereferenced `sdd-context.md` optimised for agent system-prompt injection. Contains: active scene summaries with preconditions and expected outcomes, world rules in effect, character constraints, object boundaries. Excludes: node metadata, version fields, connection graph internals.
- [ ] Format variants: `--format cursor` (Cursor rules file), `--format copilot` (GitHub Copilot instructions), `--format generic` (plain markdown for any agent). Agents should not need to know the SDD schema to use Story Complete specs as context.
- [ ] NDD migration path: a guided authoring session pattern that converts an NDD narrative hierarchy into SDD scene nodes. NDD practitioners are the warmest possible Story Complete audience — they already understand "narrative as specification" and only need the typed-edge + eval-fixture layer added.
- [ ] Notion PRD import: parse a Notion export and scaffold SDD character, object, and scene stubs from the PRD structure. User stories in Notion → scene preconditions + expected outcomes. This is the primary PM on-ramp.

**World Anvil insight — scoped content overlay:**
Pass 4 should support a `--perspective` flag that suppresses content tagged for other audiences. Example: running Pass 4 from the `player` perspective on a Curse of Strahd constellation suppresses all nodes tagged `dm-only`. This is the secrets/stakeholder-view pattern — structurally, it is a tag filter on the injected context.

**World Anvil insight — stub/draft distinction:** ✅ Implemented in schema v1.1.1.
`status: stub` is now a valid node status for foreshadow targets. Stubs pass Pass 2 with a warning and block only when referenced in `scenes[]` or `follows_from` of an `active` node. Lifecycle: `stub` → `draft` (authoring begins) → `active` (passes all four passes).

---

## Visualization Strategy: Obsidian + Juggl → Cytoscape.js

The constellation graph is a deliverable, not a nice-to-have. A reviewer must be able to see the flow of scenes, spot contradictions, identify coverage gaps, and understand the causal structure without parsing markdown. But building a custom visualizer too early is the wrong move — at Phases 1–3, the graph is still small and the structure is still stabilizing. Premature over-engineering here blocks Phase 2 adoption.

**Obsidian + Juggl (Phases 2–4):** Obsidian is already a natural home for the SDD files — the YAML frontmatter is natively readable, variable injection integrates cleanly with Obsidian's rendering, and the constellation maps directly to a vault structure. Juggl (built on Cytoscape.js) provides a working graph visualization without custom code. This gets you a functional constellation view this week. Your YAML frontmatter already has the link fields Juggl needs; Obsidian users get graph view with connection labels and type colouring as a side benefit of the plugin Wave 1.

The key insight: **Juggl's vocabulary and styling transfer directly to Cytoscape.js.** What you learn building the Obsidian + Juggl visualization — deterministic layout rules, node prominence sizing, connection type rendering, contradiction highlighting — is not wasted. The styling and layout logic ported to a custom Cytoscape.js visualizer in Phase 5.

**Cytoscape.js (Phase 5):** When the constellation reaches real size (50+ scenes, multi-character stories, cross-domain rules), Obsidian's force-directed layout becomes inadequate. You need deterministic swimlane rendering: `follows_from` chains left-to-right, parallel paths vertically aligned, with explicit layout constraints enforced by the Phase 5 graph layer. This is the moment to build a purpose-built visualizer in Cytoscape.js. By then, you have real graph complexity to design against, and your Obsidian prototype has proven the interaction model.

The principle: **not over-engineering early, but designing the migration path clearly.** Obsidian proves the SDD category in Phases 2–4 while keeping Phase 2 unblocked. Cytoscape.js becomes the production visualization once the business value is proven and the graph structure has stabilized.

---

### Phase 2 — Obsidian Plugin
*First distribution channel. Proof of concept with real users. Moved ahead of the validation pipeline because the visualiser is the primary adoption barrier — reviewers must currently read raw markdown to understand the graph.*

The plugin ships in three waves tied to downstream phase availability. Wave 1 has no external dependencies and ships at Phase 2.

**Wave 1 — ships at Phase 2 (no dependencies):**
- [ ] Node template vault for Obsidian (one template per node type, including condition and eval_result types)
- [ ] Variable rendering plugin (resolves `{{paths}}` on file open)
- [ ] Graph view enhancement: connection type labelling, node type colouring, prominence weight
- [ ] Tag-based filtering in graph view (domain filter, status filter)

**World Anvil insight — hub article pattern:**
Add an `overview` node type (or a designated `prominence: hub` flag on story nodes) that summarises an entire constellation for first-time readers. Hub nodes are navigation aids, not design documents — they are generated by the authoring assistant, not hand-authored.

- [ ] Community plugin submission

**Community launch (Phase 2 — parallel to plugin submission):**

The Obsidian plugin is the distribution artifact. The community launch is what turns distribution into adoption. These must ship together.

- [ ] Public reference constellation: publish the Three Little Pigs + Career Compass constellations as a public showcase. This stakes the typed-edge claim with working examples before any competitor does. The Three Pigs demonstrates domain-agnosticism; Career Compass demonstrates software product applicability.
- [ ] "30 minutes to first scene" starter kit: a guided authoring path that produces a working 3-node constellation (one character, one location, one object, one scene) without requiring the author to read the full schema first. The starter kit is a template vault for Obsidian with pre-filled variable injection examples and inline guidance. Methodology overhead is the primary adoption barrier; this is the answer to it.
- [ ] Category definition article: a public post establishing the typed-edge + world-rule + eval-fixture claim in the SDD category before adjacent competitors define the vocabulary. Title target: "Why Spec-Driven Development Needs a Graph." This is a timing-sensitive competitive move — publish before Phase 5 ships or the window may close.
- [ ] SDD vs. BDD comparison guide: specific, honest comparison of Story Complete scenes against Gherkin scenarios. Target audience: teams that tried Cucumber and found it brittle. This is the BDD-fatigue conversion asset.

**Wave 2 — ships when Phase 3 (Validation Pipeline) is ready:**
- [ ] Validation results surfaced as inline callouts (Pass 1–3 results per node, without leaving Obsidian)

**Wave 3 — ships when Phase 4 (LLM Authoring Layer) is ready:**
- [ ] LLM authoring assistant accessible from within Obsidian editor

---

## Phase 5 Strategy Pivot: Community Plugin Over Standalone Web App

The original Phase 5 plan was a standalone web application. Reconsideration suggests the wrong target.

**The constraint:** SDD files are markdown with YAML frontmatter—a format that lives best in file systems, not databases. The teams most likely to adopt constellation-driven development are those already working in Claude Code, Obsidian, or VS Code. These teams have a file-based workflow and collaborative git. Asking them to learn a new web UI and store their specs in a database is friction.

**The opportunity:** Obsidian is the proven distribution channel for the SDD format. The plugin scaffolding is clean: it integrates the existing meta schemas via Claude Code, provides schema-guided authoring, and surfaces validation inline at save time. The plugin becomes the sustainable governance mechanism—without guided authoring and inline validation, YAML discipline erodes as the team grows.

**The pivot:** Build Phase 5 as a **community plugin** rather than a standalone web application. The plugin adds:
- **Schema-guided node authoring:** Node creation wizard using the meta schema; templates for character, scene, story, rule
- **Inline SOLID validation:** Save-time Pass 1–3 checks with call-out errors on violations (circular follows_from, unresolved references, contradictions)
- **Reference resolution checking:** Warn when a connection target does not exist or has drifted in naming
- **Constellation panel:** A Cytoscape.js visualization panel embedded in Obsidian, replacing raw Juggl with deterministic swimlane rendering, confidence heatmaps, and contradiction highlighting

The plugin is the sustainability mechanism. It is distributable—any team adopting constellation-driven development installs the vault and the plugin. It becomes the natural packaging of the methodology itself. Viable commercialization path if the approach proves out.

**Sequence:**
1. **Phases 1–4:** Use raw Obsidian + Juggl + Dataview to validate the workflow, author the Career Compass and Three Pigs constellations, and prove the SDD category
2. **Phase 5 validation:** Identify the three most painful manual authoring steps (e.g., character creation boilerplate, scene precondition syntax, connection reference typos)
3. **Phase 5 MVP:** Build those three automation + validation points as plugin v1—node creation wizard, save validator, constellation panel
4. **Phase 5+:** Expand toward full CMS surface as the constellation grows

**MVP estimate:** 3–4 weeks in TypeScript, scaffoldable from the existing meta schemas via Claude Code. The plugin is a guided authoring surface that emerges from the schema, not a parallel invention.

---

### Phase 5 — Community Plugin (Authoring & Visualization)
*Guided authoring and in-vault visualization. The methodology becomes a package.*

**Plugin v1 MVP — ships Phase 5:**
- [ ] Node creation wizard: modal dialog with schema fields for each node type (character, location, object, scene, story, rule, condition)
- [ ] Template scaffolding: generate markdown + YAML structure on node creation, with variable injection examples pre-populated
- [ ] Save-time validator: Pass 1–3 checks run on file save; inline call-outs for violations (reference errors, circular chains, contradictions)
- [ ] Reference resolver: warn when a connection target does not exist, renamed, or drifted in structure
- [ ] Constellation panel: embedded Cytoscape.js visualization in Obsidian sidebar with deterministic swimlane layout
- [ ] Prominence rendering: node size weighted by `prominence` field; scene health colored by derived_confidence
- [ ] Contradiction highlighting: `contradicts` edges rendered distinctly; unresolved contradictions block export/merge

**Wave 2 — when collaboration patterns stabilize (Phase 5+):**
- [ ] Comment threads on nodes (leveraging Obsidian backlinks + metadata as annotation layer)
- [ ] Review and approval workflow integrated with vault comments and INVEST/SPIDR gate results
- [ ] Scoped content overlay: `--perspective` tag filter for stakeholder views (supports export to stakeholder-specific markdown)
- [ ] Confidence propagation visualization: heatmap overlay showing derived confidence decay through `follows_from` chains

**Wave 2+ — Production telemetry integration (when CI/CD and eval harness mature):**
- [ ] Connect `eval_result` nodes to production telemetry: an `eval_result` can have `source: production` in addition to `source: eval-run`, populated from real event streams
- [ ] Story success criteria dashboard: surface in constellation panel and Obsidian sidebar, showing live metric values alongside the declared thresholds
- [ ] Telemetry drift alerting: when a registered event stops firing (object was changed, event was renamed), flag the affected scene outcomes as unverified
- [ ] Instrumentation gap report: scenes that have shipped but have expected outcomes with no `telemetry` binding — the spec promises something the system cannot confirm is happening

**Confidence propagation (Phase 5+ feature):**
Each `eval_result` records a `pass_rate` for its scene. That signal should not stay local to the scene — it should propagate downstream through the `follows_from` graph. When a scene's pass_rate drops below its declared `pass_threshold`, every scene that depends on it (directly or transitively) has its confidence downgraded. The result is a product health topology: not a list of failing tests, but a map of where confidence is decaying through the system and how far that decay reaches.

Implementation:
- Each scene carries a `derived_confidence` field computed by the validation pipeline from its own `eval_result` records and the confidence of its upstream dependencies
- `derived_confidence` degrades multiplicatively: if Scene A has 0.70 confidence and Scene B follows_from Scene A with its own 0.90 pass_rate, Scene B's derived confidence is 0.63
- The Phase 5 graph visualisation surfaces derived confidence as a heatmap overlay — scenes glow by health, and the decay path is visible
- Stories whose `success_criteria` depend on low-confidence scenes are flagged in the story dashboard before a stakeholder review

**Governance adoption metrics:**

The primary trust signal for governance adoption is time compression — the ratio between time spent resolving a spec ambiguity before the harness existed versus after. The Career Compass equivalent of Anyshift's MTTR is: *"PRD defect caught in minutes via the harness vs. discovered in implementation weeks later."* Declare and baseline this metric at Phase 5.

- [ ] Baseline measurement: record how long a sync alignment meeting currently takes to resolve a spec question — establish the pre-harness baseline before Phase 5 ships
- [ ] Target ratio: spec gap detected in <5 minutes via harness vs. N days of implementation rework (N established at baseline)
- [ ] Alignment meeting reduction: track clarifying questions per sprint before and after the spec graph is in active use; a reduction in synchronous alignment is the enterprise equivalent of reduced MTTR
- [ ] `eval_result` timestamp extraction: run timestamps are already logged per evaluation; define the review-time metric and derive it from existing records rather than adding new instrumentation

**Phase complete when:** the community plugin ships (node wizard, save validator, constellation panel), constellation-driven development is proven on Career Compass and at least one external team, governance adoption metrics are declared and baselined, and the plugin is listed in the Obsidian community plugin directory.

**World Anvil insight — self-referential story nesting:**
At scale (Curse of Strahd, enterprise), some stories contain sub-stories. Rather than requiring a separate `arc.` node for every nesting level, support a `parent_story` field on story nodes pointing to another story. This is simpler than the arc abstraction and composes naturally — a story can be both a child of another story and a parent of further sub-stories. Reserve `arc` for the top-level narrative container only.

---

## Monetization Strategy

The constellation-driven development category is emerging. The Phase 5 plugin is the natural distribution mechanism—it packages the methodology and the tooling together. However, the monetization model is constrained by the cost structure and the target audience.

### Why Revenue is Limited

1. **The core is free:** The SDD format, schema files, and validation pipeline live in this open-source repository. The methodology itself cannot be monetized—it is the product category itself.

2. **The plugin is a community project:** An Obsidian community plugin has limited monetization surface. App Store economics don't apply; the plugin is free in the Obsidian community directory.

3. **LLM costs belong to the user:** Reasoning modules (Pass 4) invoke Claude. The cost of those invocations belongs to the user, not to Story Complete. Hosting or metering these calls would require a backend, which contradicts the local-first, file-based design principle.

### The Model: Bring Your Own Key + Voluntary Support

**Users provide their own Anthropic API key.** The plugin reads the key from Obsidian vault settings (encrypted, never uploaded). All Claude API calls are metered by Anthropic; users see the costs in their Anthropic billing dashboard. This removes the backend entirely and keeps the product lightweight.

**Monetization happens via voluntary support:**
- **"Buy Me a Coffee" donation link** — for teams that find the plugin valuable and want to fund continued maintenance. Position this as "fund the maintainer," not "pay for the product."
- **Sponsorship in the Obsidian plugin directory** — if Obsidian expands sponsorship opportunities for popular plugins.
- **Enterprise consulting** — help large organizations (legal, compliance, policy) design their first constellation and operationalize the governance model. This is high-touch, high-value work that a plugin cannot automate.

**No SaaS, no hosted validation, no metering.** The plugin is self-contained. Teams own their data.

### Why This Works

- **Aligns with the philosophy:** Local-first, file-based, git-native. Users are already in Obsidian and Claude; adding a plugin keeps the workflow unified.
- **Removes infrastructure risk:** No backend to maintain, scale, or secure. No billing system to implement.
- **Addresses the real constraint:** Teams adopting SDD are governance-hungry and cost-conscious. Asking them to pay for a third-party backend contradicts the value prop (transparency, auditability, local control).
- **Viable for consulting:** Constellation-driven development for regulated industries (healthcare, legal, finance) is specialized, high-stakes work. That is where revenue lives—not in SaaS tooling.

---

## The Graph as Multi-Purpose Contract

The constellation is not a visualization tool or a documentation format. It is a machine-readable contract enforced at five distinct layers simultaneously. Each layer validates a different dimension of correctness.

### 1. Specification Contract
*What the product should do.*

The scene defines the contract: given the `preconditions`, when the `interaction` occurs, the `expected_outcomes` must be satisfied at the `pass_threshold`. The graph guarantees:
- **Precondition satisfiability:** Every scene's preconditions can be produced by some earlier scene's `world_change` (reachability is deterministic, not magical)
- **No contradictions:** If two scenes make incompatible claims, the graph flags the contradiction as a merge blocker—design decisions are forced upstream
- **Complete coverage:** Every object, character, and rule appears in at least one scene (no orphaned spec elements)

**Consequence:** The spec is not a narrative document. It is an executable contract that teams agree to before implementation begins.

### 2. Instrumentation Contract
*What telemetry must be collected to verify the spec is being met.*

Each `expected_outcome` can declare a `telemetry` binding: the exact metric, event, or signal that proves this outcome is occurring in production. The graph guarantees:
- **No unmeasured outcomes:** Scenes with outcomes but no telemetry binding are flagged as instrumentation gaps (spec promises something the system cannot confirm)
- **Deterministic telemetry:** The same scene always emits the same signal; drifted or renamed events are detected by the validation pipeline
- **Outcome-to-metric traceability:** An auditor can read a scene and know exactly what production must emit to satisfy it

**Consequence:** Instrumentation is not an afterthought. It is part of the spec, not separate from it. The contract is unverifiable until the telemetry is bound.

### 3. Production Health Contract
*How confidence decays when things go wrong.*

Each `eval_result` records a `pass_rate` for its scene. Confidence propagates backward through the `follows_from` graph: when a scene's health drops, every scene that depends on it has its confidence automatically downgraded. The graph guarantees:
- **Systemic visibility:** A failure in one scene is not a local defect—it is a signal that propagates upstream, showing how far the decay reaches
- **Derived confidence topology:** A story whose success depends on a low-confidence scene is automatically flagged; stakeholder decisions can be made with full visibility
- **Multiplicative degradation:** Confidence compounds through chains, not sums—a 70% healthy foundation supporting a 90% healthy scene yields 63% end-to-end confidence

**Consequence:** Failures are visible at the system level, not hidden in isolated test results. The topology is the product health map.

### 4. Narrative Coherence Contract
*Character state and emotional arc consistency.*

The story spine declares emotional beats at each scene. The graph guarantees (via Pass 4 reasoning):
- **Character state transitions:** The character's internal state exiting one scene matches the emotional precondition entering the next (no jarring leaps)
- **Arc coherence:** The prose of each scene supports the declared emotional beat; the story is not just a checklist
- **Genre consistency:** `serialized-drama` stories must have complete emotional arcs; `product-spec` stories have optional arcs with warnings

**Consequence:** A story can be structurally valid (all preconditions satisfied, all world changes produced) and emotionally incoherent. The graph validates both.

### 5. AI Generation Contract
*The constraint set and invariants for code generation.*

(From the Long-term Vision section — when the constellation is authoritative, it becomes the specification for AI code generation.)

The prompt is no longer a description. It is a graph invariant:
> "Implement `scene.profile-completion` such that:
> — all preconditions from the reachability chain are satisfiable
> — all expected outcomes pass at the declared threshold
> — all world_change mutations are applied before the next scene begins
> — all telemetry events are emitted as declared"

The graph guarantees:
- **Spec-code alignment:** The implementation is validated against the spec, not the other way around
- **Invariant preservation:** Code generation never introduces contradictions or breaks precondition chains
- **Outcome completeness:** Every promised outcome has a corresponding assertion; no silent successes

**Consequence:** Code is generated to match the spec. The spec is not reverse-engineered from code.

### The Unified System

These five contracts are not separate concerns. They are five lenses on the same graph structure:

- **Spec contract** ensures the structure is sound (preconditions, no contradictions, coverage)
- **Instrumentation contract** ensures the structure is measurable (every outcome is verifiable)
- **Health contract** makes failures visible at the system level (confidence topology)
- **Narrative contract** ensures the structure is coherent (character state, emotional arc)
- **Generation contract** ensures code adheres to the structure (implementation soundness)

A scene that passes the spec contract but fails the instrumentation contract is incomplete—the team promised something they cannot measure. A scene that passes both but fails the narrative contract is incoherent—the user experience does not match the mechanics. A scene that passes all four but generates code that breaks precondition chains in a downstream scene violates the generation contract—the implementation is unsound.

**The graph is not a document. It is a multi-layer enforcement system.** Each layer protects a different kind of correctness. Together, they close the gap between what is promised, what is measured, what is felt, what is built, and how the system behaves under failure.

This is why the harness answers a question nobody else is answering: not "does this feature work?" but "does the product make sense?" — at the specification layer, the instrumentation layer, the emotional layer, the implementation layer, and the system health layer, simultaneously.

---

### Phase 6 — Execution Connectors
*SDD-validated stories flow downstream into execution tooling.*

**Jira:**
- [ ] Story → Epic mapping
- [ ] Scene → Story mapping
- [ ] Expected outcomes → Acceptance criteria
- [ ] INVEST/SPIDR gate results embedded in ticket metadata
- [ ] World rules → Non-functional requirements on tickets
- [ ] Sync on validation pass (only INVEST-passing, SPIDR-clean stories flow to Jira)
- [ ] Bidirectional status (Jira completion reflected back on story node as `eval_result`)

**Gherkin export:**
- [ ] Scene preconditions → Given clauses
- [ ] Scene interaction → When clause
- [ ] Scene expected outcomes → Then clauses
- [ ] Export is optional and connector-driven — not a mandatory authoring step
- [ ] Adversarial cases in `## When It Goes Wrong` exported as separate Scenario Outline variants

---

### Long-term Vision — The Story Graph as the Contract for AI-Generated Code

This is the closing of the loop the entire roadmap builds toward.

Today, AI code generation is prompted with descriptions: "build a profile completion feature." The result is code that may or may not match what the product needs, validated after the fact by tests that may or may not cover the right cases. The spec, the code, and the tests are three separate artefacts with no enforced relationship between them.

The story graph changes this. When the constellation is authoritative — validated, contradiction-free, with complete precondition chains and adversarial coverage — it becomes the specification language for AI development. The prompt is no longer a description. It is a graph invariant:

> "Implement `scene.profile-completion` such that:
> — all preconditions are satisfiable from `scene.onboarding-complete`'s world_change
> — all expected outcomes pass at the declared threshold
> — `scene.first-match-encounter`'s preconditions remain satisfiable after this implementation
> — `rule.response-latency` is not violated"

The AI code generation agent does not decide what success looks like. The graph already decided. The harness runs after generation and produces an `eval_result`. If the result fails, the agent revises. If it passes, the scene is closed. The loop from story to code to validation back to story is complete — and every step is traceable to a node in the graph.

This is not a near-term milestone. It requires a mature constellation, a running validation pipeline, and a code generation agent that can consume structured graph context. But it is the destination the architecture is designed for. Every decision in the roadmap above — the file format, the JSON front matter, the determinism boundary, the multi-pass validation — exists to make this possible.

---

## World Anvil Opportunity Map

Analysis of World Anvil's architecture identified the following opportunities for Story Complete. Items are mapped to the phase where they are addressed.

| Opportunity | Phase | Status |
|---|---|---|
| Typed directed edges (primary differentiator — WA has none) | 0 | ✅ Done |
| Tags as orthogonal secondary taxonomy | 0.5 | ✅ Done |
| `prominence` / importance levels on scenes | 0.5 | ✅ Done |
| WorldState (`condition.`) as first-class node type | 0.5 | ✅ Done |
| `eval_result` node type (Session Report analogue) | 0.5 | ✅ Done |
| `granularity` / `--depth` parameter for graph traversal | 3 | Planned |
| Scoped content overlay (secrets / stakeholder views) | 4 | Planned |
| `status: stub` for foreshadow targets | 0.5 | ✅ Done |
| Hub article / overview node pattern | 2 | Planned |
| Self-referential story nesting (`parent_story` field) | 5 | Planned |
| Tag-based graph filtering | 2 | Planned |
| INVEST/SPIDR quality gates (no WA equivalent) | 1 | Planned |
| DEEP arc health checks (`deep.d/e/p` Pass 3 rules on arc nodes) | 3 | Planned |
| QUS problem-oriented vocabulary linter (`qus.problem-oriented-vocabulary`) | 3 | Planned |
| QUS conflict-free proactive contradiction detection (`qus.conflict-free-candidate`) | 3 | Planned (schema v1.3 prerequisite) |
| BDD scene-to-Gherkin output module (`module.bdd-generation`) | 4 | Planned |
| Success criteria specification (`story.success_criteria`, `outcome.telemetry`) | 1 | Planned |
| Instrumentation registry (telemetry-to-outcome binding) | 3 | Planned |
| Production telemetry integration (live metric confirmation) | 5 | Planned |

---

## Go-to-Market and Category Definition

This section addresses the gaps the roadmap phases do not: how Story Complete establishes market position, acquires its first users, and defines the SDD category before adjacent competitors do.

### The Category Claim

Story Complete's core claim must be staked publicly and specifically before any competitor makes a similar claim with more distribution behind it:

> *Story-Driven Development requires a typed directed graph. A flat document with narrative structure is not an SDD specification — it is a PRD with a story metaphor applied to it. The graph is not a feature; it is the architecture. Without typed edges, there is no precondition chain, no world-rule scope, no integrity check, and no coverage analysis. SDD without a graph is BDD without step definitions.*

This claim appears nowhere publicly yet. It needs to exist — as a blog post, a GitHub README, or a documentation page — before Phase 5 ships.

### Adoption Sequence

**Developer-first, then PM.** Developers adopt tools that drop into existing workflows without requiring team consensus. The validation CLI + GitHub Actions integration (Phase 2) targets developers directly. A developer who installs the pre-commit hook and gets their first integrity-check report is a user before their PM has been asked to evaluate anything. PM adoption follows from developer advocacy, not the reverse. This is exactly how Cucumber, SpecFlow, and Spec-Kit grew.

**BDD practitioners first, then Notion users.** BDD practitioners already understand "spec as executable fixture" — they just find Gherkin brittle and maintenance-heavy. They need the least education. Notion users understand "spec as living document" — they need to understand why machine-parseable is better than freeform. Sequence: BDD practitioners (Phase 2 Gherkin import) → Obsidian-native document teams (Phase 4 plugin) → Notion-native PM teams (Phase 3 Notion import + Phase 5 web app).

### What Success Looks Like at Each Phase

| Phase | Success signal |
|---|---|
| Phase 2 | Obsidian plugin approved and listed in the community plugin directory; reference constellations starred/forked by external users; category definition article published |
| Phase 3 | Validation CLI installed in at least 2 external repositories; first GitHub Actions integration used by a non-author |
| Phase 4 | NDD or BDD practitioners publishing SDD-converted constellations using the migration paths |
| Phase 5 | At least one team using the standalone app for a live product specification; first enterprise POC constellation (legal contract or compliance domain) |
| Phase 6 | At least one team running SDD-validated stories through the Jira connector; first external eval_result node published against a production constellation |

### Deliberate Non-Decisions

The following go-to-market questions are deliberately deferred until Phase 4 (when there are users to learn from):
- Pricing model (open-core vs. SaaS vs. enterprise licence)
- Primary target vertical (software product teams vs. legal vs. compliance vs. game design)
- Community platform (GitHub Discussions vs. Discord vs. forum)
- Whether to seek external funding

---

## What Is Deliberately Out of Scope

- **SDD does not manage implementation.** Task estimation, sprint planning, and velocity tracking belong in the execution layer.
- **SDD does not replace design tools.** Wireframes, prototypes, and visual design live in Figma and equivalent tools. SDD is the narrative layer that informs design, not a design tool.
- **SDD does not manage code.** The transformation from product model to code is out of scope. SDD produces the validated specification; engineering produces the implementation.
- **SDD does not replace World Anvil.** World Anvil is a world-building tool for fiction writers. Story Complete is a product modelling tool that is also domain-agnostic. The overlap is superficial; the use cases are different.
