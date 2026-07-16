# The Spec Harness Landscape — State of the Art

**Is Story Complete on the right track?**
A survey of the spec-driven development field, an honest assessment of where Story Complete sits within it, and a deep look at the spine-override problem.

*Prepared: June 2026 · Research branch: `research/spec-harness-state-of-the-art` · Horizon: 12–18 months*

> **Supersession note (2026-07-16):** the "unclaimed product" claim (§ 5 — "no tool
> implements conformance testing between specs and generated code") no longer holds in
> its broad form; academic and tooling work has since converged on spec graphs, drift
> enforcement, and invariant-based conformance. See
> [`blind-spot-audit-2026-07.md`](blind-spot-audit-2026-07.md) § 0 for the updated
> landscape and the narrower differentiation claim that remains true. The rest of this
> document stands.

---

## 0. The verdict up front

Three findings, stated plainly so the rest of the document can defend them.

1. **You are not alone, and that is good news.** A whole category — *spec-driven development* (SDD) — formed in 2025–2026 around the exact problem Story Complete attacks: AI agents that produce plausible code which drifts from intent. By 2026 every major coding tool (GitHub Spec Kit, AWS Kiro, Cursor, OpenSpec, BMAD, Tessl, Google Antigravity) ships an SDD flavor. The problem is real, funded, and validated by the market. Story Complete is solving a problem worth solving.

2. **The entire field stops at the exact line where Story Complete begins.** Every one of those tools represents the spec as *flat markdown*. None of them use a typed graph, none model world-state or preconditions as first-class objects, and — per the most authoritative independent review of the category (Martin Fowler's) — **none implement conformance testing between the spec and the generated code.** Story Complete's typed directed graph + integrity validator + Marionette conformance report is a genuinely unclaimed position. The differentiation is real.

3. **The thing that is keeping you up at night is the central unsolved problem of the entire field — and it has a name.** Claude overriding the story spine and falling back on its training is not a Story Complete bug. It is *knowledge conflict*: the documented, systematic tendency of LLMs to prefer their parametric (training) memory over the context you give them. Fowler calls the SDD-tool version of it the **"control illusion."** No tool in the category has solved it. The good news: the leading academic mitigation — *grounding generation in a typed graph rather than prose* — is precisely the architectural bet Story Complete is making. The bad news: Story Complete does not yet operationalize that bet at the point of generation, and that gap is the single most important thing to close.

The honest summary: **right problem, genuinely differentiated approach, and the one risk that could sink it is shared by every competitor and is partially addressed by your own architecture — but not yet finished.**

---

## 1. What a "spec harness" is, and why the category exists now

A spec harness treats a written specification — not the code — as the durable source of truth, and provides machinery to (a) author the spec in a structured form both humans and models can read, and (b) check that what gets built actually matches it.

The category exists because of a specific failure that went mainstream in 2024–2025 when LLM coding agents did. Three failure modes recur across every write-up in the field:

- **Intent drift** — an instruction like "add login" is wildly underspecified, so the model picks defaults from its training data that rarely match what the team wanted.
- **Context decay** — as a codebase grows past the agent's effective context window, it forgets earlier decisions. Larger context windows did not fix this; "just because the windows are larger doesn't mean the AI properly picks up everything in there" (Fowler).
- **Unverifiable output** — without explicit acceptance criteria, there is no way to know whether generated code is *right*. It often passes unit tests while violating architectural patterns, breaking API contracts, or introducing security anti-patterns that only surface in production.

SDD is the field's answer: "In conventional development, code is the source of truth and documentation drifts. In SDD, the spec is the source of truth and *code* is the thing allowed to drift — because you can regenerate it" (Thoughtworks / BCMS).

This is the same thesis as Story Complete's VISION.md: *"The prompt is not the spec. The graph is."* The field agrees with the premise. The disagreement — and Story Complete's opportunity — is entirely about the *form* the spec should take.

---

## 2. The field: who is working on this, and how their thinking is evolving

The category is real and crowded. The useful frame, from Fowler, is a **maturity ladder** that the whole field is climbing:

> **spec-first** → **spec-anchored** → **spec-as-source**

- **spec-first**: write a spec, generate code once, then the code becomes the truth and the spec rots. (Most tools, in practice.)
- **spec-anchored**: the spec stays alive across changes; you keep regenerating from it. (The aspiration.)
- **spec-as-source**: the spec is the *only* maintained artifact; code is disposable output marked `// GENERATED FROM SPEC — DO NOT EDIT`. (The frontier — only Tessl openly pursues it.)

### The actors

| Tool / movement | Who | Spec form | Maturity rung | Conformance testing? | Graph / typed edges? |
|---|---|---|---|---|---|
| **GitHub Spec Kit** | Microsoft/GitHub | Many markdown artifacts, "constitution" framework; slash commands; branch-per-spec | spec-first (claims spec-anchored) | No | No |
| **Kiro** | AWS | 3 markdown files: Requirements → Design → Tasks; EARS-notation acceptance criteria | spec-first | "spec correctness" framing, but no spec↔code conformance | No |
| **Tessl** | Tessl (Series A) | Markdown specs mapped 1:1 to code files | spec-as-source (the only one) | Generates tests from spec; closest to conformance | No |
| **OpenSpec** | OSS | Proposal-centered; delta markers (ADDED/MODIFIED/REMOVED) for brownfield | spec-first | No | No |
| **BMAD** | OSS | Prompt packs + "constitution"; multi-agent role-play (PM/Architect/QA/Dev) | spec-first | No | No |
| **Google Antigravity** | Google | Model decides which specs/plans a task needs | spec-first (autonomous) | No | No |
| **Narrative-Driven Development** | narrativedriven.org | Domains / narratives / scenes / moments / rules / examples — a *narrative hierarchy* | spec-first (review-before-build) | No | **No — hierarchy, not graph** |
| **Formal methods (TLA+, P, Alloy)** | Amazon et al. | Mathematical property specifications; model checkers (TLC, Alloy Analyzer) | the rigor extreme | Yes (proofs/model checking) — but for *systems*, not product narratives | Property graphs, not narrative graphs |

### How the thinking is evolving — three observable trends

1. **Convergence on one loop.** Every major framework — Spec Kit, Kiro, OpenSpec, BMAD — has independently converged on the *same* four/five-phase loop: specify → clarify → plan → tasks → implement (→ analyze). The names differ; the structure is identical. The category has agreed on *process*.

2. **EARS notation and the "constitution."** Acceptance criteria are increasingly written in EARS (Easy Approach to Requirements Syntax) — testable, unambiguous statements — and projects carry a "constitution" of standing rules (BMAD, Spec Kit). This is the field reaching, informally, for what Story Complete has formally: *rules* and *expected outcomes* as structured, checkable objects.

3. **Toward executable specs and CI enforcement.** The most sophisticated practitioners now argue specs must be *executable* (BDD scenarios, API contract tests) and validated in CI so the build fails when code and spec diverge — "catching drift immediately rather than during quarterly reviews." This is the field groping toward the conformance check Story Complete calls the Marionette report.

**Read the trend lines and they all point at Story Complete's coordinates** — structured rules, executable acceptance criteria, CI-enforced conformance — but every actor is trying to get there *on top of flat markdown*. That is the bet Story Complete is taking the other side of.

---

## 3. The universal ceiling — where the whole field stops

This is the most important section for the "is it differentiated?" question. Drawing primarily on Fowler's independent comparison and corroborated across the field:

- **No typed edges, no graph — anywhere.** Fowler, reviewing the three leading tools, states plainly that *no tool implements graph structures or typed relationships between spec artifacts.* Specs are documents. The relationships PMs hold in their heads — *this must be true before that; this contradicts that; this changes the world for the next thing* — are never written down in any of these tools. This is exactly the gap VISION.md Piece 2 names: "existing spec artifacts describe nodes. They do not describe edges."

- **No conformance testing between spec and code — anywhere.** Fowler: "No tool appears to implement conformance testing between specs and generated code." Tessl comes closest by generating tests from specs, but nobody runs the implementation back against the spec and produces a structured pass/fail. The Marionette report is, on this evidence, an unclaimed product.

- **The "control illusion."** Fowler's sharpest finding: "Despite elaborate templates and checklists, agents don't reliably follow instructions." More markdown, bigger context windows, more phases — none of it makes the agent obey. **This is the user's spine-override problem, observed independently across the entire category.** It is not specific to Claude or to Story Complete.

- **The Model-Driven Development ghost.** Fowler's most serious warning: spec-as-source "echoes failed Model-Driven Development," combining "inflexibility and non-determinism." MDD (UML → code generation, ~2000s) failed because the models were as hard to maintain as code and the round-trip never worked. Any spec-harness aspiring to spec-as-source has to explain why it will not repeat that history. **Story Complete must have an answer to this. (Section 6.)**

The ceiling is real and consistent. Story Complete's three core assets — typed graph, integrity validator, conformance report — each sit *above* the line the rest of the field stops at.

---

## 4. Where Story Complete actually sits

Mapping Story Complete against the field, honestly:

**Genuine, defensible differentiators (no competitor has these):**

- **The spec is a typed directed graph, not a document.** `follows_from`, `contradicts`, `runs_parallel_to`, `satisfied_by` are checkable claims, not prose. This is the single biggest structural difference and the field has *nothing* equivalent.
- **World-state as first-class.** Preconditions, `world_change`, and reusable `condition.` nodes mean reachability and satisfiability are *computable*. The field writes acceptance criteria; Story Complete can ask "can this state ever be reached?" — a different and stronger question.
- **Integrity testing distinct from feature testing.** Passes 1–3 (structural, reference, semantic graph) catch *specification defects* — orphaned scenes, unsatisfiable preconditions, contradictions, coverage gaps — before code exists. VISION Piece 3's claim ("you unit-test your code; why don't you integrity-test your product?") names a category no competitor occupies.
- **Conformance as the paid gate (Marionette).** The thing the field admits it lacks.
- **Determinism boundary.** Passes 1–3 are pure Python, zero-token, deterministic. The field's checks are largely LLM-mediated and therefore non-deterministic — the very property Fowler flags as MDD's failure mode.

**The closest conceptual neighbor — and the warmest possible audience:** **Narrative-Driven Development** (narrativedriven.org). Its self-description is uncanny: *"Preserve product intent for AI-built software… when intent lives in chat, decisions get buried."* Its ontology — *domains, narratives, scenes, moments, rules, examples* — is strikingly close to Story Complete's node types, and it explicitly synthesizes BDD, DDD, EventStorming, specification-by-example, and story mapping. **But NDD is a hierarchy, not a graph.** No typed edges, no integrity validator, no conformance check. It is the same intuition stopped one level short of the graph. VISION.md already identifies NDD practitioners as the warmest conversion audience; this research strongly corroborates that — they have already accepted every premise except the one Story Complete is built on.

**What Story Complete is *not* ahead on:** distribution and time-in-market. Spec Kit has 93k+ stars and 30+ integrated agents. Kiro has AWS's IDE distribution. Tessl is funded and pushing the frontier. Story Complete's differentiation is architectural; its deficit is reach. VISION.md's own timing analysis ("months, not years") is correct and corroborated by how fast this field is moving.

---

## 5. The spine-override problem — the deep dive

> *"I have had problems with Claude overriding the story model spine of a given universe and falling back on its prior training. Which is completely unacceptable as it undermines the entire concept of a spec harness."*

This is the most important question in the document, so it gets the most rigor. The short version: **this is a known, named, actively-researched failure mode of all LLMs, it is the central unsolved problem of the entire spec-harness category, and the architecture Story Complete chose is the leading candidate to mitigate it — but mitigation has to be engineered at the point of generation, and that work is not yet done.**

### 5.1 It has a name: knowledge conflict

When a model's internal knowledge (solidified during pre-training) contradicts the context you provide, the model frequently *ignores the context and answers from parametric memory.* The literature is large and consistent:

- LLMs exhibit a systematic preference for internal memory — researchers literally call it **"stubbornness."** ("Adaptive Chameleon or Stubborn Sloth," ICLR.)
- They **amplify context that is consistent with their priors and discount context that conflicts** — a confirmation bias. ("Taming Knowledge Conflicts.")
- They are receptive to external evidence *only when it is coherent and convincing*; when the provided context is fragmentary or under-specified, they fall back on training. ("Knowledge Conflicts for LLMs: A Survey.")

Translated to your case: when the universe spine is conveyed as prose, or in pieces, or with gaps the model can "helpfully" fill, the model fills them from the most statistically likely continuation in its training — i.e., the generic version of your story, not your story. **The spine loses to the prior precisely when the spine is incomplete or unstructured at the point of generation.**

### 5.2 The field has the same wound

Fowler's "control illusion" is the same phenomenon, observed in production tools: elaborate markdown, constitutions, and checklists do not make agents obey. The dev-community consensus is blunter: *"without explicit specification, agents generate code based on their training-data defaults rather than project-specific patterns."* Every spec-harness tool is fighting your fight and none has won it. This should be reassuring (it is not a Story Complete defect) and sobering (no one gets to copy a solution).

### 5.3 Why a graph is the *right* bet against it

Here is the genuinely good news, and it is not hand-waving — it is where the research is heading. The leading techniques for forcing faithfulness all converge on **constraining or grounding generation in structure rather than trusting prose:**

- **Context-aware / contrastive decoding (CAD)** down-weights the model's prior knowledge when relevant context is present — a training-free way to make context win over memory. (Shi et al.)
- **Graph-constrained reasoning (KG-Trie)** constrains decoding so the model reasons *along the edges of a knowledge graph* and generates only graph-faithful paths — directly reducing parametric drift. (Luo et al., "Graph-constrained Reasoning.")
- **Constrained / grammar-constrained decoding** restricts output to a formal structure, removing the model's freedom to wander off-spec.
- **Citation grounding** forces every claim to point at retrieved evidence.

The throughline: **the more the model is forced to operate over an explicit, typed structure, the less it reverts to its priors.** A typed directed graph with preconditions, world-state, and contradiction edges is *exactly* the kind of explicit structure this literature says you need. Story Complete's core architectural bet is aligned with the research frontier on the precise problem the user is worried about. The graph is not just a better PRD — it is the substrate that makes grounding possible.

### 5.4 But the bet is not yet cashed — and this is the gap to close

Story Complete today validates the spec graph (Passes 1–3) and aspires to conformance checking (Marionette, Pass 4). What it does *not* yet do is **constrain the act of authoring/generation to the graph at the moment the model writes.** The serialized-JSON-with-prompt-caching pattern in VISION.md is the right *delivery* mechanism, but injecting the graph into context is necessary, not sufficient — the knowledge-conflict literature is unambiguous that *providing* context does not guarantee the model *honors* it. The missing pieces, in priority order:

1. **A conformance check that runs after generation and is allowed to fail loudly.** This is the structural defense: if the model overrides the spine, the deterministic validator catches the resulting graph violation (unsatisfiable precondition, contradicted outcome, orphaned scene) and rejects the output. *Determinism is the antidote to stubbornness.* This is the Marionette report's real strategic value — not just a paid gate, but the enforcement mechanism that makes the spine non-overridable. Prioritize it.
2. **Closed-loop regeneration.** When the deterministic check fails, feed the *specific* violation back as the next instruction ("`scene.X` precondition `Y` is no longer satisfiable; revise"). The graph turns a vague "follow the spec" into a precise, falsifiable invariant — which the literature says is exactly when models comply.
3. **Stability detection (already designed).** VISION.md's Pass 4 audit-logging idea — diff the model's output across two runs on an unchanged node, flag divergence — is a direct, sound detector for spine-override. Build it; it is your early-warning system.
4. **Structure-constrained authoring where feasible.** For node scaffolding, schema-constrained / JSON-constrained generation (already in the VISION cost architecture) is a concrete application of constrained decoding. Push it as far up the authoring loop as possible.

The principle to internalize: **you will never make the model *want* to honor the spine. You make the spine non-overridable by making every override a deterministic, catchable graph violation.** The graph is what lets you do that. No prose spec can.

---

## 6. The risk you must answer: the Model-Driven Development ghost

Fowler's sharpest warning deserves a direct response, because a VP-Eng buyer who lived through the 2000s will raise it: *spec-as-source "echoes failed Model-Driven Development," combining inflexibility and non-determinism.*

MDD failed for specific reasons. Story Complete's defense, point by point:

| Why MDD failed | Does Story Complete repeat it? |
|---|---|
| Models were as hard to maintain as the code | **Risk.** The natural-language chat authoring surface (VISION) is the mitigation — *if* it ships. Until then, hand-authoring JSON frontmatter is the MDD trap. This is the strongest argument for prioritizing the authoring layer. |
| Round-trip (code → model) never worked | **Avoided by design.** Story Complete is deliberately one-directional: spec → conformance check, not code → spec. It never tries to round-trip. |
| Generated code was rigid, regeneration lost hand edits | **Avoided.** Story Complete does not own the code (`// DO NOT EDIT` is Tessl's bet, not yours). It validates conformance and lets the implementation live wherever it lives. |
| Non-determinism made output untrustworthy | **This is the differentiator, if guarded.** Passes 1–3 are deterministic by rule (the determinism boundary). The danger is letting LLM reasoning (Pass 4) creep across that boundary. *Hold the line.* The moment correctness depends on a non-deterministic call, Fowler's critique lands. |

The verdict on the MDD risk: Story Complete's architecture is **designed to avoid three of MDD's four failure modes** and the fourth (maintainability) is contingent entirely on the authoring layer shipping. This is a defensible position — but it is contingent, and the contingency is the authoring UX.

---

## 7. Is it on the right track? The assessment

**Is it a problem worth solving?** Unambiguously yes. The market formed a whole category around it in 18 months, with Microsoft, AWS, Google, and venture-funded startups competing. The failure modes are real, expensive, and now mainstream.

**Is the approach differentiated?** Yes, genuinely and defensibly. The typed graph, world-state modeling, integrity testing, and conformance report each sit above the line where the entire rest of the field stops. This is not a crowded position — it is, on the evidence, an *empty* one.

**Can it lead to success?** Conditionally, and the conditions are knowable:

- **The spine-override problem must be answered with deterministic conformance enforcement, not better prompting.** This is the existential one. Section 5.4 is the playbook. Marionette is not just monetization — it is the enforcement mechanism. Prioritize it accordingly.
- **The authoring layer must ship to escape the MDD maintainability trap.** Until non-technical authoring exists, the graph is as hard to maintain as the code it specs — exactly MDD's fatal flaw.
- **Distribution must move at the speed of the category.** Differentiation without reach loses to reach without differentiation. VISION's "months, not years" timing read is correct.
- **The determinism boundary must hold.** It is the one thing that distinguishes Story Complete from a non-deterministic MDD redux. Defend it as the non-negotiable rule it already is.

**Net:** Story Complete is on the right track. It has correctly identified a real problem, taken a genuinely differentiated and architecturally sound position on it, and — crucially — its core bet (ground the model in a typed graph) is the same direction the research frontier is moving for the exact problem keeping the user up at night. The risks are real but they are *execution* risks (ship conformance, ship authoring, move fast, hold the determinism line), not *thesis* risks. The thesis is sound.

The one reframe worth absorbing: **stop thinking of the spine as something the model should respect, and start thinking of it as something the model cannot violate without being caught.** That shift — from persuasion to enforcement — is the whole game, and it is the thing only a graph can give you.

---

## Sources

**Spec-driven development — the category**
- Martin Fowler, *Understanding Spec-Driven Development: Kiro, spec-kit, and Tessl* — https://martinfowler.com/articles/exploring-gen-ai/sdd-3-tools.html *(primary independent comparison; source for the maturity ladder, "control illusion," no-graph and no-conformance findings, and the MDD warning)*
- Thoughtworks, *Spec-driven development: unpacking one of 2025's key new AI-assisted engineering practices* — https://www.thoughtworks.com/en-us/insights/blog/agile-engineering-practices/spec-driven-development-unpacking-2025-new-engineering-practices
- BCMS, *Spec-Driven Development (SDD): The Definitive 2026 Guide* — https://thebcms.com/blog/spec-driven-development
- *Spec-Driven Development: From Code to Contract in the Age of AI Coding Assistants* (arXiv 2602.00180) — https://arxiv.org/html/2602.00180v1
- *Understanding Specification-Driven Code Generation with LLMs: An Empirical Study* (arXiv 2601.03878, SANER 2026) — https://arxiv.org/html/2601.03878v1
- MarkTechPost, *9 Best AI Tools for Spec-Driven Development in 2026* — https://www.marktechpost.com/2026/05/08/9-best-ai-tools-for-spec-driven-development-in-2026-kiro-bmad-gsd-and-more-compare/
- Reenbit, *BMAD vs Spec Kit vs OpenSpec* — https://medium.com/@reenbit/bmad-vs-spec-kit-vs-openspec-choosing-your-spec-driven-ai-framework-in-2026-a6996b3ebb8d
- Google Codelabs, *Spec-Driven Development in Antigravity* — https://codelabs.developers.google.com/codelabs/getting-started-with-spec-driven-development-in-antigravity
- Kiro, *Kiro and the future of AI spec-driven software development* — https://kiro.dev/blog/kiro-and-the-future-of-software-development/

**Narrative-Driven Development (closest neighbor)**
- *Narrative-Driven Development — Preserve product intent for AI-built software* — https://narrativedriven.org/

**The spine-override problem — knowledge conflict & faithfulness**
- *Knowledge Conflicts for LLMs: A Survey* (arXiv 2403.08319) — https://arxiv.org/html/2403.08319v1
- *Adaptive Chameleon or Stubborn Sloth: Revealing the Behavior of LLMs in Knowledge Conflicts* (arXiv 2305.13300) — https://arxiv.org/pdf/2305.13300
- *Taming Knowledge Conflicts in Language Models* (arXiv 2503.10996) — https://arxiv.org/html/2503.10996
- *Context-faithful Prompting for Large Language Models* (arXiv 2303.11315) — https://arxiv.org/pdf/2303.11315

**Mitigations — grounding generation in structure**
- *Trusting Your Evidence: Hallucinate Less with Context-aware Decoding* (arXiv 2305.14739) — https://arxiv.org/pdf/2305.14739
- *Graph-constrained Reasoning: Faithful Reasoning on Knowledge Graphs with LLMs* (arXiv 2410.13080) — https://arxiv.org/abs/2410.13080
- Awesome-LLM-Constrained-Decoding — https://github.com/Saibo-creator/Awesome-LLM-Constrained-Decoding

**Formal methods (the rigor extreme)**
- *Enhancing Formal Software Specification with Artificial Intelligence* (arXiv 2601.09745) — https://arxiv.org/pdf/2601.09745
- *Alloy meets TLA+: An exploratory study* (arXiv 1603.03599) — https://arxiv.org/pdf/1603.03599
