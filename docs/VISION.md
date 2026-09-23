# Story Complete — Vision and Strategy

Reference document for long-term strategy, market positioning, domain expansion, and phase detail for Phases 4–6. For closed principles and foundational decisions, see [PRINCIPLES.md](PRINCIPLES.md). For active work and phase checklists, see [ROADMAP.md](ROADMAP.md).

---

## The Moat

The moat is not the format. It is not the validator. It is not determinism in the abstract. Each of those is copyable by a well-resourced competitor in a quarter.

**The moat is the cross-feature typed graph as the unit of validation.**

Every other tool in the field validates one artifact at a time. Kiro checks a single feature spec. Pact checks a single integration point. ArchUnit checks a single codebase. Spec-Kit checks a single markdown document. Each answers "is this artifact well-formed?" — a question a document can answer about itself.

Story Complete validates the *relationships between* artifacts: is this precondition satisfiable from some upstream world change, does this scene contradict that one, is this story reachable at all. That is the only question a graph can answer and a document cannot. It is also the question nobody else is asking, which is why the ground is unoccupied.

### The two conditions the moat depends on

Unoccupied ground is not the same as defended ground. The moat holds only if both of these become true:

1. **The graph must be derivable, not hand-authored.** Nobody hand-authors a typed graph for a product that already exists. If the entry cost is authoring the universe by hand, the moat is a wall around a building nobody enters. The graph has to be derived from the codebase, the issue tracker, and the git history — the human's job becomes correcting a draft, not authoring a graph.

2. **The symbolic core must get stronger than reachability checking.** The neurosymbolic field has converged on "LLM proposes, symbolic core disposes" — the same split as Rule #1. So the threat is not that models learn to self-validate; it is that a competitor bolts a stronger kernel onto their side of that boundary. Reachability checking is a weaker kernel than satisfiability solving. A `contradicts` edge that records a contradiction the author already noticed is weaker than a solver that finds one they did not.

Both conditions are tracked as the two trajectory-changing candidates in [ROADMAP.md](ROADMAP.md) Goal #16 (universe ingest; derived contradiction detection). Everything else in that goal's candidate list is an improvement. These two are the moat.

---

## Authoring Surface — Natural Language Chat

The authoring surface is a conversational interface. Users describe their product in natural language; the NSM graph builds invisibly underneath. Validation feedback — errors, warnings, suggestions — surfaces in the conversation as the graph is constructed. Users never see node types, connection semantics, or schema fields. The format is the engine. It is never the interface.

This is a design constraint, not a feature: if a user has to learn the format, the product has failed. The chat interface is the abstraction layer that makes the NSM engine accessible without teaching. People already think in stories. The product meets them there.

### Two entry points, one engine

**MCP server — free distribution channel**

An open-source Story Complete MCP server connects to Claude Desktop in one click. Users get the full conversational authoring experience: describe a product, graph builds invisibly, Pass 1–3 validation feedback surfaces in the conversation. The user's Claude subscription covers the LLM cost. Story Complete's server cost is the validator only — near zero per user. This channel is self-selecting: the people who configure an MCP server are technical early adopters who evangelize. They do the marketing.

Conversion point: when the user wants to check their implementation against the spec, they hit the hosted SaaS for the continuity report. That is the moment the MCP user becomes a paying customer.

**Hosted SaaS chat — monetizable surface**

For users without Claude Desktop or who prefer zero setup, the SaaS hosts the same conversational interface powered by the Claude API. Story Complete owns the billing relationship: users pay Story Complete, Story Complete pays Anthropic. No API key sharing. No trust problem.

### Authoring cost architecture

The authoring loop is cheap because Story Complete never pays for authoring tokens.

When Claude Code, Claude Desktop, or Cursor is the authoring surface, the user's subscription or API key covers the LLM cost. Story Complete provides the guardrails — the MCP tools, the schema, the validator — that make the LLM's output coherent. The platform carries no token cost for authoring at all. The only costs Story Complete carries are: Supabase (cents per organisation), the MCP server (stateless, near-zero per call), and continuity report generation (one deterministic pass, no LLM required for Layers 1–3).

This is not a cost optimisation. It is the architecture. When an MCP tool response requires LLM reasoning — node scaffolding, contradiction resolution, narrative feedback — Story Complete returns a structured delegation prompt rather than calling a model itself. The calling agent (Claude Code, Cursor, or any MCP client) executes that prompt locally using its own model. Story Complete constructs the prompt from the graph; the agent pays to run it. The server is a deterministic graph service. It does not hold an LLM conversation.

Pass 1–3 validation is free — pure Python, no API call, runs in milliseconds. Most feedback in the authoring loop costs nothing. When the user's chosen LLM is involved, it fires at three bounded moments only:

1. **Scaffolding** — natural language intent → structured graph node. Schema-constrained generation (JSON output, required fields fixed). Small model (Haiku-class). One call per authoring action.
2. **Semantic validation** — Pass 4 coherence checks against the graph. Larger model, but the universe context is a fixed prompt cache block. ~50% token cost reduction on every call after the first.
3. **On-demand reasoning** — contradiction resolution, INVEST/SPIDR assessment, emotional arc review. Explicitly user-triggered, not continuous. Rate-limited on free tier.

The iteration loop — describe → scaffold → validate → revise — costs one small model call (charged to the user) plus zero for all validation feedback. Pass 4 fires only when a node is structurally clean, so semantic reasoning is never paid for on a node that would fail a reference check.

### API tier

Programmatic access to the continuity report. Teams pipe their implementation through the endpoint, receive a structured JSON report, display it in their own dashboard or CI pipeline. Story Complete never sees their code. Cost per call is one Continuity run. Priced per call or per month with a run limit — predictable margin from day one.

---

## Infrastructure and OpEx Strategy: Service-Hosted, Freemium-Gated

Story Complete operates as a hosted service. The deterministic validation layer is free. The LLM/AI layer is the gated paid tier.

### Service Model

**Persistence (Supabase Postgres):** Story Complete hosts and manages the database.
- Users never provision or manage infrastructure
- Data portability guaranteed: export to markdown at any time
- Standard Postgres schema; self-hostable if required by compliance

**LLM/AI (Pass 4 reasoning, authoring assistant):** Story Complete hosts the AI service.
- Gated behind subscription tier
- Users pay Story Complete; Story Complete pays the API provider
- No API key sharing required — no trust problem for the user

### Freemium Gate

**The gate is a single rule: any server-side token consumption is a paid feature.**

| Operation | Tier | Why |
|---|---|---|
| Pass 1–3 validation | Free | Pure Python — Story Complete pays no tokens |
| Serialize, export context | Free | Deterministic — no LLM involved |
| Delegation prompts (scaffold, resolve, review) | Free | Agent runs the prompt locally; Story Complete pays nothing |
| Pass 4 reasoning | Paid | Server-side LLM call |
| Continuity AI-assisted layer (Layer 4 — semantic alignment) | Paid | Server-side LLM call |
| Full continuity report (all layers) | Paid | Includes the server-side LLM layer |

| Tier | What's included | Price |
|---|---|---|
| **Free** | Pass 1–3 validation; serialize; export context; all delegation prompt tools; MCP server (local and hosted) | $0 |
| **Pro** | All free features + Pass 4 reasoning; full continuity reports (Test + Architecture + Experience Continuity) | Subscription (TBD) |
| **API** | Programmatic continuity report generation; structured JSON output; CI/CD integration | Per call or monthly run limit (TBD) |

The gate is self-explaining to users: "If Story Complete is doing the thinking, you're on a paid tier. If your own LLM is doing the thinking, it's free."

### Try-Before-You-Buy

```
Claude Desktop + MCP server (free, zero setup for existing Claude users)
     ↓
Describe product in natural language → graph builds invisibly → validation feedback in chat
     ↓
Implementation is ready → want to check conformance → continuity report
     ↓
Sign up for Pro → first report → conversion
```

Alternatively, for users without Claude Desktop:

```
Hosted SaaS chat (free tier, no account required initially)
     ↓
Limited authoring sessions → hit the limit → upgrade prompt
     ↓
Pro tier unlocks unlimited authoring + continuity reports
```

**Result:** The MCP channel self-selects technical early adopters at zero acquisition cost. The hosted SaaS converts everyone else. Both paths converge on the continuity report as the conversion moment.

---

## Go-to-Market: Audience and Channels

The buyer is a VP Engineering or Head of Product at a Series B–pre-IPO SaaS company. The distribution strategy reaches them through three channels:

### 1. Developers (CLI + Reference Universes)

**Phase 3:** Ship open-source validator CLI and reference universes
- Free; appeals to technical early adopters
- Publish to GitHub, HackerNews, /r/programming
- Message: "Integrity testing for product specs"

### 2. Knowledge Workers (Obsidian Plugin)

**Phase 3-4:** Ship lightweight Obsidian plugin
- Free tier: deterministic validation, node templates, graph view, markdown sync
- Pro tier: LLM authoring assistant, Pass 4 review (connects to Story Complete service)
- Published to Obsidian community marketplace
- Message: "Local-first spec authoring with integrity checks"
- Drives awareness among PMs, product designers, knowledge workers

### 3. Product Leaders (Web CMS + Marketing)

**Phase 4-5:** Ship web CMS (backed by Story Complete-hosted Supabase)
- Free tier: deterministic validation, single-user authoring
- Pro tier: LLM authoring, story review, contradiction resolution
- Team tier: concurrent editing, review workflows, audit trail, team collaboration
- Message: "Product specs that scale across teams"

**Phase 4:** Ship marketing video (3-4 min screencast)
- Problem: "Your product is a graph, not a list"
- Methodology: scene-based spec with preconditions, outcomes, world change
- Demo: validator catching precondition mismatch, concurrent editing, JSON export for AI
- CTA: "Try the sandbox free; no credit card"

---

## Public Presence Strategy

The goal is not awareness. The goal is citation. Write the pieces that get quoted when someone else tries to articulate what is wrong with flat backlogs. Be the reference, not the summary.

**The brand:** Story Complete is the single public-facing name — for the product, the articles, the GitHub repo, and the plugin listings. The underlying methodology (Narrative State Machine, NSM) is internal intellectual property and is not published as a standalone framework name.

**Tagline variants under consideration:**
- *"If you can't tell a coherent story..."* — existing anchor; challenges the reader
- *"The cost of an incomplete story is a cliffhanger."* — names the human cost; connects the brand name to the failure mode it prevents
- *"Guardrails for the story your LLM is writing."* — speaks directly to AI-augmented teams; positions Story Complete as structure, not intelligence

Distribution: LinkedIn for reach within product and engineering leadership. Substack for depth and permanent URL. Cross-post everything. LinkedIn posts drive readers to Substack for the full argument.

Pace: one piece every two to three weeks. Quality over frequency. Each piece must make a single, sharp, defensible claim — not a listicle, not a framework overview, not a thought leadership paragraph. A claim you could be wrong about, and are prepared to defend.

---

## The Writing Plan

**Piece 1 — The Flat Backlog Problem**

Working title: *"Your backlog is a list. Lists cannot have integrity."*

The argument: a flat list of tickets describes work to be done. It cannot describe whether that work is coherent — whether the features it contains can be assembled into a product that makes sense. A ticket can be well-written and still contradict another ticket. A sprint can be fully delivered and still leave the product in a state no character can navigate. The backlog has no topology. It cannot tell you whether the story holds together because it was never a story.

Opening move: describe a realistic sprint that shipped everything and still broke the user journey — not because of bugs, but because two well-written tickets made incompatible assumptions about the world. Neither ticket was wrong. The product was wrong.

Closing claim: product integrity is a property of the graph, not the list. You cannot test it at the ticket level. You need a model with edges.

Target: product managers and engineering leads who have experienced this failure and don't have a name for it.

---

**Piece 2 — What a Story Complete Model Actually Is**

Working title: *"The spec artifact nobody built: a product model with edges."*

The argument: existing spec artifacts — PRDs, user stories, acceptance criteria — describe nodes. They do not describe edges. A user story says what happens. It does not say what must be true before it can happen, what changes about the world after it happens, or what other stories it contradicts. These relationships are real — every PM knows them implicitly — but they are never written down. The consequence: every handoff reconstructs them from memory, and every reconstruction introduces drift.

The Story Complete model is the artifact that captures the edges. Characters, locations, objects, scenes, stories — these are the nodes. Follows-from, leads-to, contradicts, foreshadows — these are the edges. The graph is not a new layer of process. It is the structure that was always implicit in the spec, made explicit.

Concrete demonstration: take a two-sentence user story ("As a returning student, I want to see job matches so that I can identify next steps") and show the full graph node that replaces it. Character with backstory. Location with system state. Scene with preconditions, expected outcomes, adversarial cases, and world change. The same information, but now machine-readable, integrity-checkable, and reviewer-readable without a meeting.

Closing claim: the PRD was never the spec. The story was. We just stopped writing it down.

---

**Piece 3 — What Integrity Testing Means for a Product**

Working title: *"You unit-test your code. Why don't you integrity-test your product?"*

The argument: software teams test whether features work. Nobody tests whether the product is coherent. These are different questions. A scene can pass every acceptance criterion and still be unreachable — no valid entry point leads to it. A feature can be fully implemented and still contradict an adjacent feature's assumption about the world. A rule can be documented and still be violated by three scenes that nobody cross-referenced.

These are not implementation bugs. They are specification defects. They exist in the spec before a line of code is written. Integrity testing is what catches them.

Name the four passes: structural, reference, semantic graph, LLM reasoning. The first three are deterministic. The fourth is bounded. None of them require running the software.

Closing claim: "does this feature work" is a question tests answer. "Does this product make sense" is a question the graph answers. Most teams only have the first.

---

**Piece 5 — The Cost of an Incomplete Story is a Cliffhanger**

Working title: *"Your users aren't confused. They're stuck in a cliffhanger."*

The argument: a cliffhanger is not a bug. It is a structural failure in the product story — a scene with no resolution, a precondition that was never satisfied, a feature that launched with no "and then what." The onboarding flow that leaves you on a blank page. The checkout that drops you back at the homepage. The dashboard with one metric and no next action. These are not UX problems. They are spec problems. They existed in the requirements before a line of code was written, and nobody caught them because nobody was running the story to its conclusion.

The name does the work: Story Complete is the opposite of a cliffhanger. A complete story has resolution. Every character who enters the system has a path that terminates somewhere satisfying. Every precondition is satisfiable. Every world change has a downstream scene that uses it. If the story isn't complete, the product isn't either.

Closing claim: your users don't file support tickets that say "this feature is structurally incoherent." They say "I got stuck" or "I gave up" or they just stop showing up. The cliffhanger is invisible in your analytics. It is visible in your spec graph — if you have one.

Target: PMs and product leaders who have shipped something technically correct that users still couldn't navigate. The cliffhanger is the failure mode they experienced but couldn't name.

---

**Piece 4 — Story Complete as the Contract for AI-Generated Code**

Working title: *"The prompt is not the spec. The graph is."*

The argument: AI code generation has a specification problem. The current practice is to describe a feature in natural language and ask the model to build it. The result depends entirely on how well the description was written — which is to say, it depends on the quality of the spec, which is the part nobody fixed.

A validated story graph changes the prompt. Instead of "build a profile completion feature," the instruction is: "implement this scene such that all preconditions are satisfiable from the declared upstream world change, all expected outcomes pass at the declared threshold, and the downstream scene's preconditions remain satisfiable after your implementation." The graph declares success as testable invariants, not prose.

Closing claim: the story graph is not a better PRD. It is a new kind of artifact — one that can be consumed by both humans and AI, that enforces its own integrity, and that makes the jump from "here is what we want" to "here is whether what we built matches it" traceable for the first time.

---

## The Buyer

Pain statement that opens the door: **"Your backlog is a list. Your product is a graph. Nobody is testing the difference."**

The buyer is a VP Engineering or Head of Product at a Series B to pre-IPO SaaS company. Engineering org is 50–200 people. The product has been growing faster than anyone's ability to reason about it.

What is true of this buyer:

- PMs are writing stories in Jira. Nobody is validating the model underneath them. Stories are well-formed tickets, not coherent product specifications.
- The VP Eng is being asked to report on product health. They have no coherent way to do it. They can report on velocity, coverage, incidents, and cycle time. They cannot report on whether the product makes sense as a system.
- Test coverage has grown alongside the product but it tests features in isolation. Nobody is testing whether the features assemble into coherent user journeys.
- They have budget. They can move in weeks, not quarters. The problem is real, the cost is visible, and there is a named person who owns it.

Why this is a genuine edge: this is not a hypothesized buyer. This is a person you have been. The buyer's pain is your prior experience. That is not a positioning statement — it is a genuine informational advantage.

The coherent position: a one-person product studio where the story graph methodology is both the operating system and the first product. The methodology is how you work. The product is what you are building with it. Every article published, every universe committed, every schema versioned is simultaneously a demonstration of the methodology and development of the product. The work is the proof.

---

## Public Presence Deliverables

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

## The Three-Surface Offering

```
[Author — Natural Language Chat]  →  [Validate — NSM Engine]  →  [Report]
MCP server (free)                      Pass 1–3 (deterministic)     Continuity Report (paid)
Hosted SaaS chat (free + paid)         Pass 4 (AI reasoning)        API (paid)
```

The product is not a linter. It is not a documentation tool. It is the layer between a product idea and its implementation that makes conformance computable — and the report that proves whether a generated implementation matches the spec.

Users describe. The engine validates. The report is the output. The NSM format is never visible.

**The governance assistant persona:** Naming deferred until the chat interface is closer to shipping. The name should reference authoring or narrative, not governance or validation.

**Open source strategy:** Open source the schema and the validator; sell the authoring experience and the continuity report.

- `nsm/meta.*.yaml` files: public, versioned, forkable. The schema is the methodology. It gets cited. Anyone can read it — but no one who uses the SaaS needs to.
- Validation CLI: open source. The engine validates the open schema. Power users and contributors run it directly.
- MCP server: open source. Zero-cost distribution to Claude Desktop users.
- Authoring chat surface and continuity report: the product. Hosted, subscription-gated.

---

## Genre Templates as the Authoring UX

The underlying validation system is necessarily complex — narrative framework checks, per-check severity settings, genre-aware pass execution, schema field requirements that vary by domain. That complexity belongs in the engine. It should never appear in front of a user.

In the authoring experience, this complexity is abstracted to a single selection: **genre**. A user creating a new universe picks a genre template. The template pre-configures which validation checks are active, which are suppressed, which are promoted to blocking, and which node types and vocabulary are recommended for that domain.

Built-in genre templates are the pre-configured defaults for well-understood domains:

| Template | Domain | Primary frameworks |
|---|---|---|
| `product-spec` | Software product specifications | Propp, Dramatica, Genette |
| `game-campaign` | Tabletop and narrative game campaigns | Propp, Greimas |
| `episodic-comedy` | Multi-character episodic narrative | Propp, Greimas |
| `legal-contract` | Contract and obligation modelling | Greimas (Propp suppressed) |
| `clinical-pathway` | Healthcare protocols and care pathways | Dramatica, Genette (Propp suppressed) |
| `curriculum-design` | Learning objectives and prerequisite chains | Propp, Greimas |

**Custom genres are first-class.** A user modelling an organizational compliance audit, a city planning workflow, or a domain not listed above creates a custom genre by configuring which checks fire, at what severity, and which node profiles apply. The engine is unchanged — they are authoring a new template, not modifying the framework.

This model has a direct implication for how the meta files are read. The `nsm/meta.genre-profiles.yaml` file, the narrative framework schema additions, and the validation check registry are engine internals. A first-time user never reads them. The genre template is the product surface; the meta files are the schema the template runs on.

**Implication for current development:** every schema field addition and validation check built in Phase 3 is building engine capacity. The authoring experience (Phases 4–5) will expose that capacity through genre templates and a genre editor. The current complexity is necessary scaffolding — it disappears behind the design surface when the authoring layer ships.

---

## Proof of Concept Domains

Story Complete is domain-agnostic. Validating this claim requires universes in multiple domains before distribution tooling is built.

**Short-term POCs:**
- `three-little-pigs` — Children's story. Validates: multi-character scenes, world rules as physics, three-variant `contrasts_with` cluster. ✅ Complete.
- `oss-product-brief` — Small open source product brief. Validates: Story Complete stack in a software context without enterprise complexity. ✅ Complete.
- `curse-of-strahd` — D&D campaign. Validates: large-scale universe, antagonist characters, branching arc structure. ✅ Complete.

**Medium-term POCs:**
- `enterprise-content-model` — Enterprise product modelling. Validates: team-scale collaboration, stakeholder-specific views, Jira connector requirements.

**Long-term POCs (domain expansion):**
- `clinical-care-pathway` — Healthcare protocol. Diagnosis as precondition to treatment, contraindication as `contradicts` edge, discharge criteria as terminal node cluster.
- `curriculum-design` — Learning objectives as stories. Prerequisite chains as `follows_from` edges, reachability failures, coverage gaps. ✅ Complete (`universes/curriculum-unit/`).
- `organizational-process` — Business process modelling. Approvals and handoffs as scenes, exception paths as adversarial cases.
- `public-policy` — Government service delivery. Citizen eligibility journeys, policy contradictions, service deserts.

---

## What Else Could the Story Graph Model?

The Story Complete node structure — actors in contexts, interacting with capabilities, under rules, producing world changes — is not a software concept. It is a universal modeling primitive. Any system that can be described as *who does what, where, under what constraints, with what consequences* is a candidate for a story graph.

### Legal Contracts

Characters: parties to the contract, counsel, regulator, arbitrator.
Locations: contract states — negotiation, executed, in-performance, disputed, terminated.
Objects: clauses, obligations, rights, representations, deliverables, remedies.
Scenes: contract execution, obligation trigger, breach event, cure period, dispute resolution.
Rules: governing law, jurisdiction, statute of limitations, force majeure conditions.

A contract as a graph makes obligations traceable. The `contradicts` connection becomes a legal risk detector — clauses that cannot both be true are spec conflicts.

### Corporate Compliance Audits

Characters: auditor, compliance officer, control owner, regulator, executive sponsor.
Objects: controls, policies, evidence packages, findings, remediation plans.
Scenes: control test execution, finding documentation, management response, remediation verification.
Rules: regulatory requirements (SOX, GDPR, ISO 27001).

### City Planning and Zoning

Characters: developer, resident, city planner, council member, environmental reviewer.
Objects: permits, zoning variances, development proposals, environmental assessments.
Rules: building codes, setback requirements, height limits, land-use restrictions.

### Clinical Care Pathways

A diagnosis scene is a precondition to a treatment scene. A contraindication is a `contradicts` edge between two treatment stories. Missing discharge criteria are gaps in the terminal node cluster.

### Curriculum Design

Learning objectives are stories. Prerequisites are `follows_from` edges. A curriculum with a reachability failure — calculus required before algebra is taught — is a design defect, not a sequencing preference.

### Organizational Process Design

A process node that nobody can reach is an orphaned design defect. An approval step that preconditions itself is a cycle. Exception handling with no terminal success state is a process that can trap people indefinitely.

### Public Policy and Citizen Services

Policy contradictions — two stories making incompatible eligibility claims — are graph failures. Service deserts — entire populations with no reachable path to any benefit — are coverage gaps.

### Deal Closings (M&A, Financing)

The domain already speaks the language. Lawyers call the things that must be true before a deal closes *conditions precedent* — the same idea as a scene's `preconditions`. The closing checklist is a story; each consent, filing, and signature is a scene whose `world_change` satisfies a condition. A condition nothing produces — a third-party consent nobody is assigned to obtain — is an unsatisfiable precondition. Two deal terms that cannot both hold are a `contradicts` edge.

### Incident Runbooks and Disaster Recovery

Characters: on-call engineer, incident commander, service owner.
Locations: the systems and environments under incident.
Scenes: detect, contain, fail over, restore, verify, close.
Conditions: `backups-verified`, `traffic-drained`, `service-restored`.

A runbook step that assumes a state no earlier step creates is an orphaned scene. An emergency path with no terminal "resolved" state is a runbook that can strand the responder mid-incident — the same trap as an exception path with no success state.

### Threat Models and Attack Trees

The attacker is a character. What the attacker already controls is the precondition set; a compromise is a `world_change`. Security controls are rules declaring `applies_to` against the capabilities they protect. An attack path with no rule in effect is an unguarded route; a control that governs nothing reachable is dead weight.

### Safety-Critical Procedures

Aviation checklists, manufacturing changeovers, lockout/tagout. Each check is a scene; "power isolated" is a condition that must hold before "open panel". An out-of-order step is a precondition failure, and a safety rule no procedure applies is an invariant with nothing to govern.

### Construction Sequencing

Inspections are gates: foundation before framing, framing before electrical. This joins up with zoning — the permit is the entry condition for the whole build. Work scheduled before its inspection can pass is unsatisfiable; two trades on the same site at the same time are `runs_parallel_to` with a shared-state conflict.

### Insurance Claims and Benefit Eligibility

Claimant journeys are stories; exclusions are rules. A coverage clause and an exclusion that can both apply to the same case is a `contradicts` edge. A claim type with no reachable path to payout is a coverage gap.

### Clinical Trial Protocols

Eligibility, enrolment, study arm, stopping rules. A study arm no patient can qualify for is unreachable. A rule for stopping the trial early that no scene can trigger is an invariant that never fires.

### Employee Lifecycle and HR Policy

Hire, onboard, review, promote, exit — approvals as scenes. An approval that must be signed off by the person requesting it is a cycle. A role with no promotion path is a character with no reachable next story.

### What Makes a Domain a Good Fit

The graph earns its keep where mistakes are *structural*: steps with gates, rules written by many hands, and failures that come from how the pieces fit together rather than from any one piece. That is exactly what the validator catches — a step that can never be reached, two rules that cannot both be true, a path that never ends, a population with no route through at all.

It is a poor fit where the substance is mostly quantitative (financial models, physical simulations) or has no real sequence (brand or visual design). Those domains have mistakes, but not ones a typed graph can see.

The strongest early candidates are domains where the core idea already has a name in the field — *conditions precedent* in deal closings, *prerequisites* in runbooks and curricula. There, Story Complete is not teaching a new concept; it is enforcing one practitioners already use and currently check by hand.

---

## Deterministic Visualized Graphs

A deterministic graph layout is one where the same structure always produces the same visual output. This is not a cosmetic preference — it is a communication guarantee.

The design principle: **the graph renders from the structure, not from force-directed physics.** Causal chains (`follows_from`) flow left to right. Parallel paths (`runs_parallel_to`) are vertically aligned. Contradictions (`contradicts`) are rendered in a distinct visual register. Node prominence weights visual size. The same universe viewed on two different machines produces the same layout.

**Chronological layout** is the primary axis. The horizontal axis is time — earlier scenes on the left, later scenes on the right, determined by `follows_from` depth from the root. The vertical axis is populated by character or domain grouping. This gives every universe a natural swimlane layout.

Determinism matters most outside software. In legal, zoning, and compliance work, people currently argue over prose. A layout that is identical for every viewer lets the graph serve as a shared record: a council member, an auditor, and opposing counsel can all point at "this box, left of that box" and mean the same thing.

This is a Phase 4 / Phase 5 design constraint, not an implementation detail.

---

## Competitive Landscape and Timing

The Story Complete category is forming now. Three well-resourced actors are approaching the same unclaimed position from adjacent angles. The window is measured in months, not years.

### Actors to Watch

**GitHub Spec-Kit (Microsoft)** — 71k stars, open source, CLI-first. Flat markdown specs today; no typed edges, no graph integrity. Watch for: any mention of "graph" or "typed connections" in the changelog.

**Kiro (AWS)** — Spec-driven IDE with "spec correctness testing." Three flat markdown files today; no graph. AWS IDE distribution is formidable. Watch for: graph layer, narrative vocabulary additions.

**Tessl (Series A)** — Most ambitious vision: "humans write specs, AI writes all code." Specs are documents today; no graph. Best-funded pure-play competitor. Watch for: Series B announcement.

**Jira Product Discovery + Atlassian Teamwork Graph** — Generic typed links exist ("blocks," "relates to"); no spec-graph semantics. Watch for: "narrative traceability" or "spec-level dependency types."

**Narrative Driven Development (narrativedriven.org)** — Closest conceptual competitor targeting product teams. Hierarchy-based, not graph-based; no typed edges. Lower threat, higher conversion opportunity — NDD practitioners are the warmest possible Story Complete audience.

### Response Strategy by Phase

| Threat | Response | Phase |
|---|---|---|
| Spec-Kit adds typed edges | CI/CD integration already shipped; Story Complete has world rules + eval fixtures they don't | 3 |
| Kiro adds graph layer | Obsidian plugin + Claude plugin already in users' hands | 2 |
| Tessl announces graph spec format | Category definition article already public; typed-edge claim already staked | 2 |
| Jira adds spec-graph semantics | Execution connector already published; Story Complete positioned upstream of Jira | 6 |
| NDD tooling matures | Offer NDD-to-Story Complete migration path | 4 |

### The Timing Constraint

Story Complete needs one public, working distribution artifact before any of these actors adds graph semantics to their product. That artifact is the **Obsidian plugin** (Phase 2) with graph view and node templates. The **validation CLI + GitHub Actions** (Phase 3) is the follow-on that makes the integrity checker drop into developer workflows in under five minutes.

---

## Visualization Strategy: Obsidian + Juggl → Cytoscape.js

**Obsidian + Juggl (Phases 2–4):** Obsidian is already a natural home for the Story Complete files. Juggl (built on Cytoscape.js) provides a working graph visualization without custom code. Your YAML frontmatter already has the link fields Juggl needs.

The key insight: **Juggl's vocabulary and styling transfer directly to Cytoscape.js.** What you learn building the Obsidian + Juggl visualization — deterministic layout rules, node prominence sizing, connection type rendering, contradiction highlighting — is not wasted when moving to Cytoscape.js in Phase 5.

**Cytoscape.js (Phase 5):** When the universe reaches real size (50+ scenes, multi-character stories, cross-domain rules), Obsidian's force-directed layout becomes inadequate. You need deterministic swimlane rendering: `follows_from` chains left-to-right, parallel paths vertically aligned, with explicit layout constraints. By then, real graph complexity exists to design against, and the Obsidian prototype has proven the interaction model.

---

## Infrastructure and OpEx Strategy

### Principle: Minimize Operations Burden

Story Complete infrastructure prioritizes **managed services over self-hosted** to minimize OpEx (operational cost + time spent managing infrastructure).

**Phases 2-3: Zero Cost, Zero Ops (GitHub + Obsidian)**
- Markdown files are stored in GitHub (free public repos)
- Obsidian plugin provides local-first authoring experience
- Git is the distribution and backup mechanism
- No database, no server, no ops
- Cost: $0/month
- Ops burden: ~1 hour/month (git workflows)

**Phase 4+: Minimal Cost, Zero Ops (Supabase + Web CMS)**

When multi-user concurrent editing is needed:
- **Supabase** (managed Postgres): handles persistence, auth, realtime
  - Free tier: covers Phase 4 small teams indefinitely
  - Starter tier: $25/month (covers 95% of team use cases)
  - Pro tier: $125/month (for scale)
- **Web CMS backend**: FastAPI or Django, deployed on serverless (Railway, Render, or similar)
- **Markdown export**: periodic snapshots to GitHub for distribution and review

**Why this matters:**
- Self-hosted Postgres: $10-50/month server + ~10 hours/month operational work
- Supabase: $25/month + ~0 hours/month (fully managed)
- Total OpEx comparison: Managed services cost 10x less when you account for operational time

**Architecture:**
```
Phase 2-3:
  Markdown ← Obsidian (local) ← → GitHub (distribution)
  
Phase 4+:
  Supabase DB ← → Web CMS UI
       ↓ (export on publish)
    Markdown → GitHub (snapshots for review, distribution)
```

### AI-Ready Format: Universe Serialization

Before Phase 4 ships, universes must be available in an **AI-optimized format**: a single unified JSON representation per universe containing all nodes, explicit graph structure, complete prose, and embedded schema metadata. This is generated by `tools/serialize.py` after validation passes.

**Why a separate format:** Markdown source files are human-authored and human-editable (source of truth). But AI systems need:
- All nodes in one atomic read (no multi-file I/O)
- Complete, untruncated prose (not 300-char summaries)
- Explicit graph edges (no inference needed)
- Template variables resolved or annotated
- Metadata self-sufficient (no reaching for external schema files)

**Design:**
- **Input**: a valid universe directory (post-validation)
- **Output**: `{universe}.json` (~1.2MB for career-compass; fits in prompt with caching)
- **Structure**: `{ universe, nodes[], edges[], metadata }`
- **Generated**: automatically after successful validation; included in git after release
- **Consumed by**: Claude API (with prompt caching for efficiency), analysis tools, AI agents

**Prompt caching pattern:**
```
System prompt: "You are an NSM validator..."
Cache block: {universe.json}  ← Marked ephemeral (50% token savings on re-reads)
User query: "Why does scene.first-match-encounter fail?"
```

**Implication for CMS:** The CMS reads/writes to Supabase and exports to markdown as distribution artifacts. JSON is regenerated as a compile step. This keeps the live editing surface (CMS), human-readable distribution format (markdown), and AI consumption surface (JSON) cleanly separated.

---

## Phase 4 — LLM Authoring Layer

*The authoring assistant. Pass 4 validation. The product becomes interactive.*

- [ ] Implement `tools/serialize.py` — generate unified JSON per universe
- [ ] Authoring prompts for each node type (character, location, scene, etc.)
- [ ] Implement Pass 4: LLM reasoning with injected structured context
  - [ ] Character consistency across scenes (including secondary_characters)
  - [ ] Adversarial coverage adequacy
  - [ ] Free-prose coherence against character attributes
  - [ ] INVEST/SPIDR natural language feedback for stories that fail the gate
- [ ] Story review generator: produce stakeholder summaries from story + scene files
- [ ] Contradiction resolution assistant: explain the design decision required to resolve a `contradicts` connection
- [ ] Register `module.bdd-generation` — converts a scene's `## Expected Outcomes` and `## When It Goes Wrong` sections into Given/When/Then Gherkin text
- [ ] ~~Register `module.qus-gate`~~ — QUS problem-oriented criterion is an authoring expectation only; no automated enforcement planned (vocabulary check removed as unenforceable)
- [ ] Register all LLM calls in `nsm/meta.reasoning-modules.yaml`

**Pass 4 audit logging:** Every Pass 4 call logs: the prompt template used (by module ID and `prompt_version`), the structured context injected, and the raw output. Logs stored as `eval_result` nodes with `source: pass4-reasoning`. Stability detection: when the same node is checked on two consecutive runs against an unchanged file, diff the outputs. Significant divergence is a signal that the prompt is underspecified or the node's prose is genuinely ambiguous.

**Reasoning module patterns:**
- **Capability-to-node** — given a natural language description, produce a draft `object.` node
- **Node review** — given a completed node, assess narrative coherence and character consistency
- **Failure classification** — when an `eval_result` records a fail, produce a structured root-cause classification
- **Authoring plan** — before a single node is written, take a user goal and propose the scene sequence, character set, and precondition chain

**AI-inferred edge proposals:** `module.edge-inference` — input: two candidate nodes; output: proposed connection type with rationale. Human confirms, rejects, or modifies.

**Claude plugin:** A natural distribution surface for the authoring layer. Surfaces the authoring assistant, Pass 4 review, and failure classification directly in Claude.ai without requiring a standalone application. Target: Phase 4 alongside the Obsidian plugin Wave 3.

**Coding agent context format:**
- [ ] `nsm-context export` command: produces a flattened, dereferenced `nsm-context.md` optimised for agent system-prompt injection
- [ ] Format variants: `--format cursor`, `--format copilot`, `--format generic`
- [ ] NDD migration path: guided authoring session that converts an NDD narrative hierarchy into Story Complete scene nodes
- [ ] Notion PRD import: parse a Notion export and scaffold Story Complete stubs from the PRD structure

**World Anvil insight — scoped content overlay:** Pass 4 should support a `--perspective` flag that suppresses content tagged for other audiences (e.g., `dm-only` in Curse of Strahd).

---

## Phase 5 Strategy Pivot: Community Plugin Over Standalone Web App

The original Phase 5 plan was a standalone web application. The file-based workflow of Story Complete fits teams already in Claude Code, Obsidian, or VS Code — adding a web UI with a database is friction against the core value proposition.

**The pivot:** Build Phase 5 as a **community plugin** rather than a standalone web application:
- **Schema-guided node authoring:** Node creation wizard using the meta schema
- **Inline validation:** Save-time Pass 1–3 checks with call-out errors on violations
- **Reference resolution checking:** Warn when a connection target does not exist or has drifted
- **Universe panel:** Cytoscape.js visualization panel with deterministic swimlane rendering, confidence heatmaps, and contradiction highlighting

**Sequence:**
1. Phases 1–4: Use raw Obsidian + Juggl + Dataview to validate the workflow
2. Phase 5 validation: Identify the three most painful manual authoring steps
3. Phase 5 MVP: Build those three automation + validation points as plugin v1
4. Phase 5+: Expand toward full CMS surface as the universe grows

### Phase 5 — Community Plugin (Authoring & Visualization)

**Plugin v1 MVP — ships Phase 5:**
- [ ] Node creation wizard: modal dialog with schema fields for each node type
- [ ] Template scaffolding: generate markdown + JSON structure on node creation
- [ ] Save-time validator: Pass 1–3 checks run on file save; inline call-outs for violations
- [ ] Reference resolver: warn when a connection target does not exist, renamed, or drifted
- [ ] Universe panel: embedded Cytoscape.js visualization in Obsidian sidebar
- [ ] Prominence rendering: node size weighted by `prominence` field
- [ ] Contradiction highlighting: `contradicts` edges rendered distinctly

**Wave 2 — when collaboration patterns stabilize:**
- [ ] Comment threads on nodes
- [ ] Review and approval workflow integrated with INVEST/SPIDR gate results
- [ ] Scoped content overlay: `--perspective` tag filter for stakeholder views
- [ ] Confidence propagation visualization: heatmap showing derived confidence decay

**Confidence propagation:** Each `eval_result` records a `pass_rate` for its scene. That signal propagates downstream through the `follows_from` graph. When a scene's pass_rate drops below its `pass_threshold`, every scene that depends on it has its confidence downgraded multiplicatively (e.g., 0.70 × 0.90 = 0.63 end-to-end confidence).

**Governance adoption metrics:**
- [ ] Baseline: record how long a sync alignment meeting currently takes to resolve a spec question
- [ ] Target ratio: spec gap detected in <5 minutes via harness vs. N days of implementation rework
- [ ] Alignment meeting reduction: track clarifying questions per sprint before and after the spec graph is in active use

---

## Monetization Strategy

### The Model: Grassroots SaaS

Story Complete targets hobbyists, indie developers, startups, and small teams. The TAM is large; the price per team is small; the operating cost is near zero for the authoring surface (deterministic validation is free, LLM cost is bounded by the prompt caching architecture). This combination — low price, low cost, large volume — keeps the product accessible and keeps downmarket competitors uneconomical: they would need the same volume at the same price with the same margin to compete, which requires building the full NSM engine stack.

**Free permanently:**
- MCP server: full conversational authoring via Claude Desktop; LLM cost is the user's subscription
- Hosted SaaS chat (limited sessions): authoring with Pass 1–3 validation feedback
- Open source validator CLI and schema

**Pro (subscription):**
- Unlimited hosted SaaS authoring sessions
- continuity reports: Test Continuity + Architecture Continuity + Experience Continuity
- Pass 4 semantic reasoning (contradiction resolution, INVEST/SPIDR, emotional arc review)
- Report history and diff across commits

**API:**
- Programmatic continuity report generation
- Structured JSON output for CI/CD integration and custom dashboards
- Priced per call or monthly run limit

### Why the continuity report is the right paid gate

The free tier delivers the authoring value: users get a validated spec graph through natural language conversation at no cost. The paid tier delivers the conformance value: proof that the implementation matches the spec. These are distinct moments in the workflow — the authoring happens once per feature, the conformance check happens on every meaningful commit. The recurring nature of the Continuity check is what justifies a recurring subscription.

### Why Not BYOK

Asking users to provide their own LLM API key introduces a trust problem: users reasonably wonder whether their key is used for other users' requests. The cleaner model — service-owned API keys, subscription pricing — removes that concern. Users pay Story Complete; Story Complete pays Anthropic. No credential sharing required.

---

## The Graph as Multi-Purpose Contract

The universe is a machine-readable contract enforced at five distinct layers simultaneously.

### 1. Specification Contract
Given the `preconditions`, when the `interaction` occurs, the `expected_outcomes` must be satisfied at the `pass_threshold`. Precondition satisfiability, no contradictions, complete coverage.

### 2. Instrumentation Contract
Each `expected_outcome` can declare a `telemetry` binding: the exact metric, event, or signal that proves this outcome is occurring in production. Scenes with outcomes but no telemetry binding are flagged as instrumentation gaps.

### 3. Production Health Contract
Each `eval_result` records a `pass_rate` for its scene. Confidence propagates backward through the `follows_from` graph. A failure in one scene is not a local defect — it is a signal that propagates upstream.

### 4. Narrative Coherence Contract
The story spine declares emotional beats at each scene. Pass 4 validates character state transitions and arc coherence.

### 5. AI Generation Contract
The prompt is not a description. It is a graph invariant:
> "Implement `scene.profile-completion` such that all preconditions are satisfiable, all expected outcomes pass at the declared threshold, all world_change mutations are applied before the next scene begins, and all telemetry events are emitted as declared."

### The Unified System

These five contracts are not separate concerns — they are five lenses on the same graph structure. A scene that passes the spec contract but fails the instrumentation contract is incomplete. A scene that passes both but fails the narrative contract is incoherent. **The graph is not a document. It is a multi-layer enforcement system.**

---

## Phase 6 — Execution Connectors

*Story Complete-validated stories flow downstream into execution tooling.*

**Jira:**
- [ ] Story → Epic mapping
- [ ] Scene → Story mapping
- [ ] Expected outcomes → Acceptance criteria
- [ ] INVEST/SPIDR gate results embedded in ticket metadata
- [ ] World rules → Non-functional requirements on tickets
- [ ] Sync on validation pass only
- [ ] Bidirectional status

**Gherkin export:**
- [ ] Scene preconditions → Given clauses
- [ ] Scene interaction → When clause
- [ ] Scene expected outcomes → Then clauses
- [ ] Adversarial cases exported as separate Scenario Outline variants

---

## Long-term Vision — The Story Graph as the Contract for AI-Generated Code

When the universe is authoritative — validated, contradiction-free, with complete precondition chains and adversarial coverage — it becomes the specification language for AI development.

> "Implement `scene.profile-completion` such that:
> — all preconditions are satisfiable from `scene.onboarding-complete`'s world_change
> — all expected outcomes pass at the declared threshold
> — `scene.first-match-encounter`'s preconditions remain satisfiable after this implementation
> — `rule.response-latency` is not violated"

The AI code generation agent does not decide what success looks like. The graph already decided. The harness runs after generation and produces an `eval_result`. If the result fails, the agent revises. If it passes, the scene is closed. The loop from story to code to validation back to story is complete — and every step is traceable to a node.

This is not a near-term milestone. It requires a mature universe, a running validation pipeline, and a code generation agent that can consume structured graph context. But it is the destination the architecture is designed for.

---

## World Anvil Opportunity Map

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
| INVEST/SPIDR quality gates (no WA equivalent) | 1 | ✅ Done |
| DEEP arc health checks | 3 | ✅ Done |
| QUS problem-oriented vocabulary linter | 3 | ⛔ Removed (unenforceable — hardcoded term list gives false confidence) |
| QUS conflict-free proactive contradiction detection | 3 | Planned (schema v1.3 prerequisite) |
| BDD scene-to-Gherkin output module | 4 | Planned |
| Success criteria specification | 1 | Planned |
| Instrumentation registry | 3 | ✅ Done |
| Production telemetry integration | 5 | Planned |

---

## Go-to-Market and Category Definition

### The Category Claim

Story Complete is a **system ontology tool**: a formal, validated graph of the concepts, relationships, and constraints that define how a product works. This is not a new layer of process — it is the structure that was always implicit in the spec, made explicit and machine-checkable.

> *Story Complete requires a typed directed graph. A flat document with narrative structure is not a Story Complete specification — it is a PRD with a story metaphor applied to it. The graph is not a feature; it is the architecture. Without typed edges, there is no precondition chain, no world-rule scope, no integrity check, and no coverage analysis. Story Complete without a graph is BDD without step definitions.*

This claim needs to exist publicly — as a blog post, a GitHub README, or a documentation page — before Phase 5 ships.

### Adoption Sequence

**Developer-first, then PM.** Developers adopt tools that drop into existing workflows without requiring team consensus. The validation CLI + GitHub Actions integration (Phase 3) targets developers directly. PM adoption follows from developer advocacy, not the reverse.

**BDD practitioners first, then Notion users.** BDD practitioners already understand "spec as executable fixture" — they find Gherkin brittle and maintenance-heavy. They need the least education. Sequence: BDD practitioners (Phase 2 Gherkin import) → Obsidian-native document teams (Phase 4 plugin) → Notion-native PM teams (Phase 3 Notion import + Phase 5 web app).

### What Success Looks Like at Each Phase

| Phase | Success signal |
|---|---|
| Phase 2 | Obsidian plugin listed in the community directory; reference universes starred/forked by external users; category definition article published |
| Phase 3 | Validation CLI installed in at least 2 external repositories; first GitHub Actions integration used by a non-author |
| Phase 4 | NDD or BDD practitioners publishing Story Complete-converted universes using the migration paths |
| Phase 5 | At least one team using the plugin for a live product specification; first enterprise POC universe |
| Phase 6 | At least one team running Story Complete-validated stories through the Jira connector |

### What Was Declined and Why

Before the Narrative Integrity Framework was adopted: items that were explicitly not adopted.

| Item | Decision | Reason |
|---|---|---|
| Taxonomy renaming (`prd.`, `nfr.`, `persona.`, `eval.`) | Declined | Erases the `location.`/`object.` distinction, which the graph depends on; `eval.` collides with `eval_result.` |
| `focalization_level` field on every node | Declined | Conceptual label, not machine-enforceable; the `exposes` field does the enforcement work |
| `meta.solid-rubric.yaml` references | Declined | File does not exist; referencing a phantom schema creates dangling references |
| n8n verification loop | Deferred to Phase 3 | Requires Phase 2 validator CLI and a deployment pipeline; logged in `meta.scalability-constraints.yaml` |

### Narrative Framework Deferred Items

**Dramatica character/object eligibility** — Dramatica's Character/Object relationship requires that a character can only exercise an object they have the Ability or Motivation to use. Implementing it requires character nodes to declare typed attributes that can be matched against object preconditions — a Phase 2 schema addition. Until then, this is covered only by Pass 4 reasoning. `cov.signal-reaction-symmetry` (B4) covers the Dramatica action-reaction half; eligibility enforcement is deferred to Phase 2.

**n8n verification loop** — The four-framework verification loop (Proppian sequence, Greimas role check, Dramatica symmetry, Genette focalization) can be wired as an n8n automation: changes in Git trigger a webhook that runs all four gate checks against affected scenes and stories, then posts a report to Slack or GitHub. This requires a running validator CLI (Phase 3), a deployment pipeline, and an n8n instance. Rules fire correctly without it — automation is a delivery optimization, not a correctness requirement. Target: Phase 4 or later.

---

### Deliberate Non-Decisions

The following are deferred until Phase 4 (when there are users to learn from):
- Pricing model (open-core vs. SaaS vs. enterprise licence)
- Primary target vertical
- Community platform (GitHub Discussions vs. Discord vs. forum)
- Whether to seek external funding
