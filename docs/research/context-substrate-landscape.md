# Context Substrates: Landscape and Defensibility

**Date:** 2026-07-12
**Question:** What other approaches organise context into a validated substrate for downstream consumers, what can Story Complete steal from them, and is LLM advancement eroding Story Complete's position?

---

## Executive summary

Three findings change the picture.

**1. Kiro already ships derived contradiction detection using an SMT solver.** It auto-formalizes EARS acceptance criteria into SMT-lib implications and solves for satisfiability, detecting inconsistency, incompleteness, and ambiguity ([Kiro, deep spec analysis](https://kiro.dev/blog/deep-spec-analysis/)). Story Complete's `contradicts` edge does not *detect* contradiction — it *records* one the author already noticed. That is the wrong way round, and it is the gap most likely to make Story Complete look primitive in a head-to-head demo. It is also entirely fixable, and fixing it is the single largest capability upgrade available.

**2. The "long context kills structure" threat is the weakest of the four, and the evidence is against it.** Across 18 frontier models, accuracy degrades 30–50% well before the documented context limit, with a U-shaped lost-in-the-middle curve ([Chroma Research, *Context Rot*](https://www.morphllm.com/context-rot)). Structure's value was never storage. It is **selection** — computing which 3% of the spec matters for this task. That value is independent of window size.

**3. The "authoring cost never pays back" threat is the real one, and the evidence is on the pessimist's side.** A 2026 study across 138 repositories found LLM-generated repository context files *reduced* agent success rates (−0.5% to −2%) while increasing cost 20–23%; human-written ones helped by only ~4% at up to 19% extra cost ([Gloaguen et al.](https://arxiv.org/html/2602.11988v1)). Rego's adoption history is a cautionary tale of the same shape ([Permit.io](https://www.permit.io/blog/no-one-wants-to-write-rego)). Böckeler explicitly compares spec-driven development to Model-Driven Development, which died of inflexibility and overhead ([Fowler/Böckeler](https://martinfowler.com/articles/exploring-gen-ai/sdd-3-tools.html)).

**The strategic conclusion:** Story Complete's moat is not the format, not the validator, and not determinism in the abstract. It is **the cross-feature typed graph as the unit of validation** — everything else in the field validates one artifact at a time. That moat holds only if (a) the graph can be *derived* rather than hand-authored, and (b) the symbolic core gets stronger than reachability checking.

---

# Part 1 — The Landscape

Eleven approaches, each mined for the one mechanism worth stealing.

## A. Spec-driven development tools — the direct competitors

**What they are.** GitHub Spec Kit (93k+ stars, v0.8.7, Python CLI, 30+ agents supported), Kiro (AWS agentic IDE), Tessl (the only one pursuing spec-as-source). Böckeler's taxonomy is the useful frame: **spec-first** (spec written, then discarded), **spec-anchored** (spec persists and evolves), **spec-as-source** (humans edit only the spec; code carries `// GENERATED FROM SPEC - DO NOT EDIT`). Most tools only reach spec-first. Tessl is the only one aspiring past it, and runs a Spec Registry of 10,000+ library specs.

**Weaknesses Böckeler names:** workflow inflexibility (a bug fix shouldn't need the multi-document ceremony), review burden (verbose markdown is tedious to review), incomplete AI adherence (agents ignore specs anyway), functional-vs-technical confusion, and unclear target user. She draws the MDD parallel and lets it sit there.

**What Kiro actually does — and this is the important part.** Three stages: refinement, auto-formalization, logical analysis.
- EARS clauses map mechanically to implications: `WHERE/WHILE/WHEN/IF` → antecedent, `THE ... SHALL` → consequent.
- Requirements are translated into **SMT-lib** and solved. "Is there any situation in which all the acceptance criteria hold simultaneously?"
- Four defect classes detected: wrong level of detail, **ambiguity**, **inconsistency**, **incompleteness**.
- Ambiguity is detected by **semantic entropy**: sample multiple LLM formalizations of the same requirement, measure semantic (not syntactic) divergence, and prompt the user when divergence is high.
- Stated limitation: without an explicit domain model of impossible scenarios, the solver flags contradictions in situations that cannot actually occur.

**Steal:** (1) SMT-based satisfiability, not just graph reachability. (2) Semantic entropy as an ambiguity detector — an elegantly *bounded* use of an LLM whose decision rule stays deterministic.

**Note the limitation Kiro admits:** it lacks a domain model of what is possible. Story Complete *is* a domain model. Kiro's blocker is Story Complete's foundation.

## B. Palantir Ontology — the enterprise incumbent

Palantir is emphatic that the Ontology is **not** a semantic layer. It is the fourfold integration of **data, logic, action, and security** ([Palantir docs](https://www.palantir.com/docs/foundry/architecture-center/ontology-system)). Objects, properties, and links are the *semantic* elements — the nouns. **Actions and functions are the *kinetic* elements — the verbs**, staged as scenarios, governed by the same access controls as the data, written back to enterprise substrates.

Gartner named semantic layers and GraphRAG top data trends for 2026. The ontology-as-agent-context thesis is now consensus in enterprise AI.

**Steal:** the kinetic layer. Story Complete has semantics and some logic. It has no model of what actions a downstream consumer may take, no permission model on the graph, and no writeback. `eval_result` is the seed of a closed loop but is inert — an immutable record nothing reads.

## C. SHACL — constraints as data

W3C's Shapes Constraint Language validates RDF graphs under a **closed-world assumption** (unlike OWL). Node shapes and property shapes, a rich constraint vocabulary (cardinality, value type, enumeration, pattern), and detailed conformance reports.

The structural lesson has nothing to do with RDF: **SHACL separates the shape from the data and from the engine.** The constraints are themselves authorable, versionable, shippable artifacts.

**Story Complete's biggest structural weakness is here.** Its ~90 validation rules are hardcoded Python checks with BR IDs catalogued in a markdown file. The rules are not data in the substrate. An engine that only runs *your* rules is a linter. An engine that runs *the user's* rules is a platform. The `genre-profiles` concept in VISION.md is exactly this insight, unbuilt.

## D. Policy-as-code — the adoption warning

OPA/Rego vs. Cedar. Rego is powerful and nobody wants to write it — one developer reported 30–40 hours to become competent; Permit.io's post is literally titled *"Everyone Loves Policy as Code, No One Wants to Write Rego."* Cedar won on **readability** (you can look at a policy and understand it immediately) and formal verifiability, and is 42–60× faster.

**Steal:** if you build a declarative rule language (item C), ship Cedar-grade legibility, not Rego-grade power. And the default rule set must be good enough that the median user never authors a rule at all.

## E. Contract testing (Pact) — the gate mechanism

Everyone remembers the contract. The mechanism that matters is **`can-i-deploy`**: a Broker persists verification results, and deployment is gated on "has every consumer's contract been verified against this provider version?" Bidirectional contracts let both sides publish their view and the Broker cross-verifies.

**Steal:** a **conformance ledger**. Story Complete's merge gate today validates the *spec*. Marionette checks spec-vs-implementation but produces a *report*. Persist those results keyed by (spec version, implementation commit) and you get `can-i-merge`. A report is a one-off purchase. A gate is a subscription.

## F. Fitness functions / ArchUnit — the adoption mechanism

Architecture rules encoded as executable tests, run on every commit in CI, objective and continuous. The reason they stuck: **they live inside the test suite the team already runs, in the language they already write.** Not a separate artifact, not a separate review step.

**Warning:** an external validator operating on a separate artifact is a second thing to maintain. The closer Story Complete's gate is to "a test that fails," the lower its adoption tax.

## G. Terraform — the reconciliation loop

Desired state (config) vs. actual state (reality), reconciled by `refresh`, diffed by `plan`, with scheduled drift detection. Three remediation paths: **apply** (force reality to match the spec), **import** (adopt reality into the spec), or **fix state**.

This is the most transferable loop in the entire landscape.

- Story Complete's universe = the config.
- Marionette = `plan`.
- **`import` does not exist.**

Nobody hand-authors a typed graph for an existing product. `terraform import` for specs — derive a draft universe from a codebase, issue tracker, and git history, then have humans *correct* it — is plausibly the highest-leverage unbuilt feature in the roadmap. Correction cost is an order of magnitude below authoring cost.

## H. Assurance cases (GSN / SACM) — the missing node types

Safety-critical engineering's answer to "prove the system is sound." Goals (claims) decompose via Strategies into sub-goals, terminating in Solutions (evidence), with **Context, Assumptions, and Justifications as first-class nodes**. SACM 2.0 makes this machine-readable and exchangeable, with reusable argument fragments.

**Steal:** `assumption.` as a node type. Story Complete has `decision_log` — a prose field. GSN makes the *warrant* (why this decomposition is valid) into a checkable node, so an invalidated assumption propagates as a graph failure rather than a comment nobody re-read. This is also the shape of the product-health argument the VP Eng buyer wants and cannot currently construct: *claim → strategy → evidence*, where `eval_result` nodes are the evidence.

## I. EARS — the interface lesson

Rolls-Royce's requirements syntax: `WHEN [trigger] THE SYSTEM SHALL [response]`. Five templates. Learnable in ten minutes. It is what makes Kiro's SMT formalization tractable.

Story Complete's `preconditions` / `world_change` are *more* structured than EARS. EARS won adoption anyway, because it is a **sentence template, not a schema**. The lesson is about the authoring surface, not the model.

## J. dbt — selective validation and exposures

Two mechanisms worth taking.

- **`state:modified+`** — select only nodes that changed, plus their downstream closure, and validate just those. Story Complete validates the entire universe on every run. Fine at 50 nodes. Not fine at 5,000, and the gate has to be fast enough to be invisible (see F).
- **`exposures`** — declare the downstream consumers of a model, so lineage extends *past the boundary of the repo* into the tools that read it.

## K. Agent harnesses — the absorption threat, measured

AGENTS.md is now stewarded by the Agentic AI Foundation under the Linux Foundation, adopted by 60,000+ projects. It looks like the harness swallowing the context layer.

The measurement says otherwise ([Gloaguen et al., 2026](https://arxiv.org/html/2602.11988v1)) — four agents, SWE-bench Lite (300 tasks) plus a new AGENTbench (138 tasks from 12 niche repos with developer-written context files):

| Condition | Success rate | Cost | Steps |
|---|---|---|---|
| LLM-generated context files | **−0.5% / −2%** | +20% / +23% | +2.45 / +3.92 |
| Human-written context files | **+4%** | up to +19% | +3.34 |

Codebase overviews did not meaningfully help agents find relevant files. The paper's blunt conclusion: *"unnecessary requirements from context files make tasks harder,"* and developers should *"include only minimal requirements."*

**Two implications, and they point in opposite directions.**

The comforting one: the harness-native context layer has a **low ceiling** (+4%, from hand-written files) and machine-generated context is actively harmful. AGENTS.md is not going to absorb cross-feature typed graph validation, because a deliberately general standard cannot carry a schema or a semantics.

The uncomfortable one: **more context is not better.** Any feature whose value proposition is "inject the whole universe into the prompt" is on the wrong side of this result. `nsm-context export` in its full-universe form is exactly that.

## L. Neurosymbolic verification — the frontier is moving toward you

The convergent architecture across VeriGuard, Event-B Agent, autoformalization surveys, and AWS's Automated Reasoning checks (>99% soundness on held-out data) is identical: **the LLM proposes, a symbolic core disposes.** Proofs are grounded in a sound symbolic kernel and pass a deterministic verification stage.

That *is* Story Complete's determinism boundary (Rule #1). The field is validating the architecture, not obsoleting it.

Meanwhile, self-verification remains unreliable: the premise that verification is easier than generation is now actively contested, and RLVR-trained models are documented as overconfident about their own incorrect outputs.

**The threat is not "the model learns to check itself." It is "a competitor bolts on a stronger symbolic core than yours."** Kiro has already done this. Story Complete's symbolic core is graph reachability. SMT is strictly stronger.

---

# Part 2 — Defensibility

## What is genuinely durable

**1. The determinism boundary.** Rule #1 is not a performance choice, and the entire neurosymbolic literature now agrees. Converging, not eroding.

**2. Cross-feature, cross-artifact graph integrity.** This is the real moat and it is genuinely unoccupied. Kiro's SMT analysis runs *within one feature spec*. Pact validates *one integration point*. ArchUnit checks *one codebase's* module structure. SHACL validates *one graph* against shapes someone else wrote. Nobody is asking "does feature A's world_change satisfy feature B's precondition, three stories downstream, under rule C." That question requires typed edges across the whole product, and Story Complete is the only thing that has them.

**3. Context selection under context rot.** As long as attention degrades non-uniformly with input length — and 18 frontier models say it does — computing *which* subset of the spec is relevant to a task retains value regardless of window size. Note that Story Complete's own `CLAUDE.md` already specifies a superb six-step story-scoped read sequence. **That discipline is better than anything the product ships.** It exists as instructions to a model rather than as a product primitive. That is a shipped feature waiting to be extracted.

## What is commodity, or becoming so

- **Contradiction as a bookkeeping field.** `contradicts` records what a human noticed. Kiro derives it. This will read as primitive within a year.
- **Markdown + frontmatter as a format.** Zero moat. Never had one.
- **"Structured spec beats a prose prompt."** Every SDD tool claims this now. It is table stakes and it is no longer an argument.
- **The validator as a linter.** Ninety passing fixtures is excellent engineering and a weak product claim. Buyers do not purchase rule counts.

## The four threats, ranked honestly

**#1 — Authoring cost never pays back. (Severe.)**
The evidence stacks up: Rego's adoption curve, MDD's death, Böckeler's review-burden critique, and a controlled study showing generated context files *hurt*. Story Complete asks for ~12 node types, 9 typed edge types, and a validation catalogue — for a product that already exists and already has a backlog. No VP Eng is going to hand-author that.

The mitigation is not "make authoring easier." It is **ingest**. Derive the draft graph; make humans *correct* it. Every other threat on this list is survivable. This one is existential, and it is the reason to reorder the roadmap.

**#2 — A competitor bolts on a stronger symbolic core. (High, and mis-stated in the original framing.)**
The threat was posed as "models self-validate." They don't, and the literature says they won't soon. But Kiro didn't need the model to self-validate — it bought an SMT solver. Reachability checking is a weaker kernel than satisfiability solving, and the gap is visible in a demo.

**#3 — Agent harnesses absorb the layer. (Moderate.)**
Real, but the ceiling is low and measurable (+4%). Harnesses will absorb memory and instructions. They will not absorb typed cross-feature graph semantics, because a general standard cannot carry a domain model. The correct response is already in VISION.md and unbuilt: **be inside the harness (MCP server, skill), not adjacent to it.** A tool that ships as a competing surface loses; a tool that ships as an MCP server the harness calls wins.

**#4 — Long context makes structure moot. (Low, and the evidence is against it.)**
Retire the "it fits in the window" argument entirely — it was never the real one, and it gets weaker every quarter. Replace it with selection and enforcement, both of which are indifferent to window size.

## The claim worth staking

> Every spec tool in the field validates one artifact at a time. Story Complete validates the relationships *between* them. That is the only question a graph can answer and a document cannot — and it is the question nobody else is asking.

Two conditions must hold for that to remain true: the graph must be **derivable**, and the kernel must be **stronger than reachability**.

---

# Part 3 — Ranked enhancement candidates

| # | Candidate | Borrowed from | Threat addressed | Effort |
|---|---|---|---|---|
| 1 | **Universe ingest / graph derivation** | Terraform `import`; Kiro auto-formalization | #1 Authoring cost | High |
| 2 | **Derived contradiction detection (SMT)** | Kiro deep spec analysis | #2 Symbolic core | High |
| 3 | **Task-scoped context export by default** | Gloaguen et al.; own CLAUDE.md | #1, #4 | Low |
| 4 | **Selective validation (`state:modified+`)** | dbt | #1 (gate latency) | Low |
| 5 | **Conformance ledger + `can-i-merge`** | Pact Broker `can-i-deploy` | Monetization | Medium |
| 6 | **Declarative rule language (genre profiles as data)** | SHACL; Cedar's legibility | Platform vs. linter | High |
| 7 | **Semantic entropy ambiguity gate** | Kiro | #2 | Medium |
| 8 | **`assumption.` as a typed node** | GSN / SACM | Buyer's health report | Medium |
| 9 | **`exposes` / kinetic layer** | Palantir; dbt exposures | Impact analysis | Medium |

### The two that change the trajectory

**1. Universe ingest.** Point it at a repo, a Jira project, and a git history. Emit a draft universe: every node `status: stub`, every inferred edge carrying a confidence score, every unresolved reference flagged. The human's job becomes *correcting a draft*, not *authoring a graph*. This is the difference between a tool with a 40-hour onboarding cost and one with a 40-minute one — and the Rego story tells you precisely which of those two gets adopted.

Kiro's admitted limitation is the proof this is the right shape: it flags false contradictions *because it has no domain model*. Story Complete's whole thesis is the domain model. Ingest is the bridge between what Story Complete has and what everyone else needs.

**2. Derived contradiction detection.** Compile `preconditions`, `world_change`, and `rules_in_effect` into SMT-lib; solve for unsatisfiable configurations. A solver is deterministic, so this lives inside Pass 3 without touching Rule #1 (`z3-solver` is a single stdlib-adjacent dependency, which does cost the "no dependencies beyond stdlib + PyYAML" property — worth the trade).

This converts `contradicts` from a field an author fills in to a defect the engine *finds*. That is the difference between a documentation format and a verification engine, and it is the single change that most sharpens the demo.

### The cheap wins worth doing first

**3 and 4 are near-free.** The story-scoped read sequence in `CLAUDE.md` is already written and already better than the product's own export. Ship it as `nsm-context export --scope story.X`, make full-universe export the exception rather than the default, and you are on the right side of the Gloaguen finding instead of the wrong one. Selective validation via the lineage graph then makes the merge gate fast enough to be invisible — which is exactly the property that made fitness functions stick.

### One uncomfortable observation

The reference universes prove domain-agnosticism to *you*. To a VP Engineering evaluating a governance tool, *Curse of Strahd* as the largest universe in the repo reads as a hobby project. That is a positioning cost being paid silently. Worth deciding deliberately whether to keep it in the shop window.

---

## Sources

- [Böckeler / Fowler — *Understanding Spec-Driven Development: Kiro, spec-kit, and Tessl*](https://martinfowler.com/articles/exploring-gen-ai/sdd-3-tools.html)
- [Kiro — *Requirements analysis: catching requirement bugs before they become code*](https://kiro.dev/blog/deep-spec-analysis/)
- [Kiro — Feature Specs / Requirements-First Workflow](https://kiro.dev/docs/specs/feature-specs/requirements-first/)
- [Gloaguen et al. — *Evaluating AGENTS.md: Are Repository-Level Context Files Helpful for Coding Agents?*](https://arxiv.org/html/2602.11988v1)
- [Chroma Research — *Context Rot: How Increasing Input Tokens Impacts LLM Performance*](https://www.morphllm.com/context-rot)
- [Palantir — *The Ontology system*](https://www.palantir.com/docs/foundry/architecture-center/ontology-system)
- [Palantir — *Connecting Agents to Decisions*](https://blog.palantir.com/connecting-agents-to-decisions-277dee8ddb40)
- [Permit.io — *Everyone Loves Policy as Code, No One Wants to Write Rego*](https://www.permit.io/blog/no-one-wants-to-write-rego)
- [Oso — *OPA vs Cedar vs Zanzibar*](https://www.osohq.com/learn/opa-vs-cedar-vs-zanzibar)
- [PactFlow — *Pact is dead, long live Pact: the future of contract testing*](https://pactflow.io/blog/bi-directional-contracts/)
- [Pact Docs — Introduction / `can-i-deploy`](https://docs.pact.io/)
- [HashiCorp — *Detecting and Managing Drift with Terraform*](https://www.hashicorp.com/en/blog/detecting-and-managing-drift-with-terraform)
- [dbt — Node selection syntax (`state:modified+`)](https://docs.getdbt.com/reference/node-selection/syntax)
- [Oracle — *Validating RDF Data with SHACL Constraints*](https://docs.oracle.com/en/database/oracle/oracle-database/26/rdfrm/validating-rdf-data-shacl-constraints.html)
- [*SHACL Validation in the Presence of Ontologies*](https://arxiv.org/pdf/2507.12286)
- [Wikipedia — *Easy Approach to Requirements Syntax* (EARS)](https://en.wikipedia.org/wiki/Easy_Approach_to_Requirements_Syntax)
- [Argevide — *Assurance Case Guide Part 1: Argument Structure* (GSN)](https://www.argevide.com/documents/assurance-case-guide.pdf)
- [*A Neurosymbolic Approach to Natural Language Formalization and Verification*](https://arxiv.org/html/2511.09008v1)
- [*Event-B Agent: Towards LLM Agent for Formal Model Synthesis and Repair*](https://arxiv.org/pdf/2605.17475)
- [*Mind the Gap: Examining the Self-Improvement Capabilities of LLMs*](https://arxiv.org/pdf/2412.02674)
- [InfoQ — *Fitness Functions for Your Architecture*](https://www.infoq.com/articles/fitness-functions-architecture/)
- [Year of the Graph — *Beyond Context Graphs* (Vol. 30, Spring 2026)](https://yearofthegraph.xyz/newsletter/2026/03/beyond-context-graphs-how-ontology-semantics-and-knowledge-graphs-define-context-the-year-of-the-graph-newsletter-vol-30-spring-2026/)
