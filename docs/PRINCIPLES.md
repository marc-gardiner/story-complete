# Story Complete — Principles

These are the closed, foundational decisions. They are not revisited without a documented reason.

---

## What We Are Building

A **system ontology tool** for product teams — and a collaborative narrative product modeller.

A Story Complete universe is a formal, validated graph of the concepts (node types), relationships (typed directed edges), properties (schema fields), and constraints (validation rules) that define how a system works. This is what an ontology is: an explicit specification of a domain's structure. Story Complete applies that rigour to product design, where the domain is the product and the ontology is authored as narrative — because narrative structure naturally captures the causal and temporal relationships a flat backlog cannot: who acts, where, under what preconditions, with what consequences.

Teams design their products as a graph of stories — rich characters, locations, objects, scenes, stories, arcs, and world rules — with an LLM-powered authoring assistant and a multi-pass validation pipeline that enforces structural integrity, cross-file consistency, and narrative coherence.

Typed directed edges between narrative nodes, world rules as first-class physics, and scenes as self-contained eval fixtures are the mechanisms. They are not themselves the differentiator — they are what makes the differentiator possible. What no existing tool does is validate the **relationships between** artifacts rather than one artifact at a time. That claim, and the two conditions it depends on, are stated in [VISION.md](VISION.md) § The Moat; this document records only the structural commitments that follow from it.

The design space is genuinely unoccupied. Competing approaches have looked at it and declined — World Anvil refused to build typed edges despite sustained user demand — which is evidence the ground is available, not evidence it is defended.

---

## Human Experience Principles

These are declared counter-decisions to the failure modes of heavy AI-augmented process. Story Complete is optimised for the human experience of working with AI, not for the completeness of the process artefact set.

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

This is directly relevant to Story Complete. The scene is the atomic unit of the story graph. But scenes as currently modelled capture what happens and what changes — not the emotional register of the character moving through them. A story can be structurally valid (all preconditions satisfied, all world changes produced, no contradictions) and emotionally incoherent: the character arrives at the results page in a state of anxiety, has a perfectly successful matching experience, and the story never acknowledges the transition from anxious to confident. The emotional arc is a design gap, not a missing test.

The emotional arc across a story is the sequence of character states — internal, affective, not just systemic. The scene already captures external state change (`world_change`). The story spine captures internal state change: what the character is feeling at the start of each scene, and how that feeling shifts as a result of what happens.

**What this means for the schema:**

`scene.character_state` — the character's emotional or motivational state *entering* this scene. Not the system state (that is `preconditions`) — the internal state.

```json
"character_state": {
  "emotional": "anxious",
  "expectation": "results may not reflect her actual skills",
  "fear": "the system will show her jobs she is obviously underqualified for"
}
```

`scene.character_state_after` — the character's internal state *leaving* this scene on the happy path.

```json
"character_state_after": {
  "emotional": "cautiously hopeful",
  "shift": "the relevance signal made the ranking legible; she understood why the top result ranked first"
}
```

`story.emotional_arc` — an ordered array of beat declarations on the story node, naming the emotional beat at each scene in the story.

```json
"emotional_arc": [
  { "scene": "scene.profile-completion", "beat": "investment — she put effort in; the system now owes her something" },
  { "scene": "scene.first-match-encounter", "beat": "reckoning — does what came back match what she put in?" },
  { "scene": "scene.match-explanation-review", "beat": "recognition — she understands why, not just what; trust is conditional" },
  { "scene": "scene.saving-a-result", "beat": "commitment — she saved something; she has a next step" }
]
```

The beats name the emotional event, not just the plot event. A story whose emotional arc reads "does task, does task, does task, completes task" has not been written as a story — it has been written as a checklist.

**Validation implications:**

- A story with `emotional_arc` declared can be checked by Pass 4 for arc coherence: does the prose of each scene support the declared beat?
- A story with a broken emotional arc — where the character arrives in an emotional state inconsistent with the previous beat — is a Layer 3 defect. The structure validates; the story does not hold.
- Pass 4 can compare `scene[n].character_state_after` against `scene[n+1].character_state` and flag mismatches.
- Genre profiles affect emotional arc validation: `product-spec` makes `emotional_arc` optional with a warning if absent; `serialized-drama` makes it required.

`character_state`, `character_state_after`, and `story.emotional_arc` are schema v1.3 additions. They are additive — existing nodes without these fields continue to validate. They become required fields under the `serialized-drama` genre profile.

Pass 4 emotional arc coherence check is a Phase 3 reasoning module: `module.emotional-arc-review`.

---

## Foundational Decisions

### 1. Story Complete is the design layer. Jira is the execution layer.

Story Complete produces a validated product model: characters, stories, scenes with verified precondition chains, adversarial coverage, and no unresolved contradictions. That model is the input to implementation planning. The transformation from product model to implementation plan — breaking stories into tasks, estimating, sequencing — is a distinct, highly technical step that happens downstream.

Jira integration is a future connector, not a core concern. When built, it is a sync layer: Story Complete-validated stories flow into Jira as well-formed tickets. Jira is never the authoring surface. Story Complete is upstream.

### 2. The file is the unit of storage. Markdown is the portable format; Postgres is the live database.

**Phase 2-3 (local-first):** One markdown file per node, stored in GitHub. Files are the canonical source of truth. A derived graph index is maintained for querying, validation, and collaboration — but when the index and the files diverge, files win and the index is rebuilt. This gives portability, version control, LLM-native authoring, and human readability without a database dependency.

**Phase 4+ (team CMS):** PostgreSQL (via Supabase) is the live persistence layer for concurrent editing. Markdown files are exported snapshots for distribution and review. This separation is intentional: the database handles live state (concurrent edits, branching, audit trails); markdown remains the portable, human-readable, version-controlled interchange format.

**Why this split:**
- Markdown in Git (Phase 2-3) is free, portable, and requires no ops
- Postgres in Supabase (Phase 4+) is managed, supports concurrent editing, costs $0-25/month
- Both export to markdown for GitHub distribution
- Markdown remains portable; no vendor lock-in if you later self-host Postgres or migrate databases
- JSON is a derived, read-optimized view for AI consumption (see Principle 3 and Phase 4 in VISION.md)

**Key implication:** The authoring surface and persistence layer can change between phases, but markdown and git remain the distribution and backup layers for all phases.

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

**Obsidian plugin and Claude plugin first — in parallel.** The Story Complete file format is natively readable in Obsidian. The Obsidian plugin adds node templates, variable rendering, validation results, and graph view enhancements. The Claude plugin surfaces the authoring assistant and Pass 4 reasoning conversationally, directly in Claude.ai — no file system required. Both target the same Phase 4 milestone.

**Standalone web application second.** Adds real-time team collaboration, role-based access, comment threads, review workflows, and the full authoring experience.

**Execution connectors third.** Story Complete-validated stories sync downstream into execution tooling (Jira, Gherkin export, delivery pipeline integration). These are adapters, not the product.

---

## Narrative Framework Responsibility Assignment

Four narrative theory frameworks each govern exactly one structural relationship in the spec graph. This partitioning is a closed foundational decision — every integrity rule in the Narrative Integrity Framework maps to exactly one cell in this table.

| Framework | Governs | Mechanism | Pass 3 rules |
|---|---|---|---|
| **Propp** | Rule × Location — moving to a new location triggers the correct spine function or interdiction | `spine_function` on location nodes; scene-level transition check | `propp.sequence-violation` (block), `propp.location-transition-violation` (warn, narrative only), `propp.acquisition-outcome-required` (warn, product-story only) |
| **Greimas** | Integrity between Stories — a rule must not switch from Constraint to Feature across story boundaries without a recorded narrative reason | `actant_roles` on rule nodes; cross-reference with `contradicts` | `greimas.undeclared-actant-role` (warn), `greimas.opponent-without-mitigation` (warn) |
| **Dramatica** | Character × Object eligibility (deferred to Phase 2) + Signal × Reaction symmetry (active) | `outcome_type` on `world_change` entries; character attribute typing in Phase 2 | `cov.signal-reaction-symmetry` (warn) |
| **Genette** | Scene × Object knowledge boundary — a scene knows only what its object exposes | `exposes` on object nodes | `genette.focalization-violation` (warn) |

### Genre Scoping

Not all rules apply to all universe genres. Rules are scoped as follows:

| Rule | Applies to | Exempt |
|---|---|---|
| `greimas.undeclared-actant-role`, `greimas.opponent-without-mitigation` | All genres | — |
| `propp.sequence-violation` | All genres | — |
| `propp.location-transition-violation` | `narrative` genre only | `product-story` universes |
| `propp.acquisition-outcome-required` | `product-story` genre only | `narrative` universes |
| `cov.signal-reaction-symmetry` | `product-story` genre only | `narrative` universes |
| `genette.focalization-violation` | All genres (opt-in) | — |

**Genre tagging prerequisite:** `propp.location-transition-violation` and `propp.acquisition-outcome-required` require a universe-level `universe_genre` field or tag-derived genre classification before they can be scoped correctly. Career Compass and Plausible Analytics are `product-story`; Three Pigs is `narrative`.

---

## What Is Deliberately Out of Scope

- **Story Complete does not manage implementation.** Task estimation, sprint planning, and velocity tracking belong in the execution layer.
- **Story Complete does not replace design tools.** Wireframes, prototypes, and visual design live in Figma and equivalent tools. Story Complete is the narrative layer that informs design, not a design tool.
- **Story Complete does not manage code.** The transformation from product model to code is out of scope. Story Complete produces the validated specification; engineering produces the implementation.
- **Story Complete does not replace World Anvil.** World Anvil is a world-building tool for fiction writers. Story Complete is a product modelling tool that is also domain-agnostic. The overlap is superficial; the use cases are different.
