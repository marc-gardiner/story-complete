# Domain-Driven Design: What to Borrow, and What It Would Change

**Date:** 2026-07-30
**Question:** Domain-Driven Design has been in wide use for twenty years and overlaps
Story Complete's concerns more than any standard already surveyed. Which of its ideas
should Story Complete adopt, in what form, and what are the ramifications of each?
**Companion:** [`modelling-standards-map.md`](modelling-standards-map.md) surveys contracts,
guards, events, and shapes. **DDD is the section that document is missing** — and, as § 0
below argues, the missing citation for its own headline conclusion.

> **Sourcing note.** DDD is cited by originator, not URL: Eric Evans, *Domain-Driven
> Design* (2003, the "blue book"); Vaughn Vernon, *Implementing Domain-Driven Design*
> (2013, the "red book"). Verify links before any external publication.

---

## 0. The verdict up front

**DDD is the safest external body of thought Story Complete can borrow from — safer than
SysML, RDF, or UML — because it has no notation, no metamodel, and no tooling gravity.**

`modelling-standards-map.md` § 0 sets the rule that governs every adoption:

> standards are **export targets and vocabulary, never the internal model.** The moment
> the graph has to *be* valid SysML or valid RDF, we inherit that standard's ceiling and
> its tooling gravity.

Every other standard in that document carries a format that tempts you across that line.
DDD carries none. There is nothing to be "valid DDD" against — no schema, no reasoner, no
interchange file. Its entire contribution is *vocabulary and strategic structure*, which
is exactly the layer the map calls the highest-return and lowest-risk work available. So
the § 0 rule is satisfied automatically, and the adoption can go **deeper** than for any
lettered standard without incurring the MDD ceiling the map warns about.

Three tiers, in priority order:

1. **Free naming of what already exists.** *Ubiquitous Language* is the glossary and the
   domain-vocabulary registry. *Bounded Context* is the universe. *Aggregate* is the story
   over its scenes. Zero code; pure legibility; imports twenty years of legitimacy.
2. **One genuinely new structural layer.** A *Context Map* across universes — the typed
   relationships **between** universes, which the graph cannot currently express because
   every edge type is within-universe. This is the one place DDD points at capability
   rather than vocabulary.
3. **A stated policy.** *Core-Domain distillation* — a name for where authoring and review
   energy already concentrates (Career Compass over the POCs; `prominence: major` over
   `minor`).

**The meta-point.** `modelling-standards-map.md`'s conclusion #1 is *"Vocabulary first…
the highest-return work in the document."* The intellectual origin of that very idea — that
a rigorous shared language between domain experts and the model is load-bearing and must be
maintained as an artifact — is Evans' **Ubiquitous Language**. DDD is not a new candidate to
weigh against the others; it is the source the vocabulary-first thesis was already standing
on, uncredited.

**Two things not to do**, stated here so the rest of the document is read in their light:
adopting DDD does **not** mean importing its tactical persistence patterns (Repository,
factories), which contradict a decided ADR; and it does **not** mean the graph must ever
*be* DDD-shaped. See § 5.

---

## 1. A five-minute orientation (enough to weigh the ramifications)

DDD splits into two halves, and the split is the single most important thing to hold onto
when reading the rest of this document, because Story Complete's fit is lopsided across it.

- **Strategic DDD** — how you carve a large domain into models and draw boundaries between
  them: Ubiquitous Language, Bounded Context, Context Map, Core/Supporting/Generic
  subdomains. This is design *philosophy and structure*. **This is where almost all of
  Story Complete's leverage is.**
- **Tactical DDD** — the in-context building blocks: Entity, Value Object, Aggregate,
  Domain Event, Repository, Domain Service, Factory. These are *implementation* patterns
  for an object-oriented codebase. Story Complete borrows **one** of them as framing
  (Aggregate) and treats the rest as an explanatory lens, not a design to adopt.

The reason the fit is strong at all: DDD's founding purpose is *modelling a domain
faithfully in a language a non-programmer can speak*. That is precisely what a Story
Complete **universe** is — a domain model authored by a PM, readable without code. Most
tools DDD was written for had to reverse-engineer the domain out of a codebase; Story
Complete starts from the domain model and checks code against it. The direction-of-proof
inversion that `modelling-standards-map.md` § 1 draws against UML holds here too, and it is
*why* the strategic half fits while the tactical half mostly does not.

---

## 2. Strategic DDD — adopt as vocabulary now

Each subsection gives the DDD definition, the Story Complete mapping, and — the part that
matters for "ramifications" — **what naming it changes, what it explains, and what it
costs.**

### 2.1 Ubiquitous Language → the glossary + `meta.domain-vocabulary.yaml`

**DDD:** a shared, rigorous vocabulary used identically by domain experts, in prose, and in
the model; drift between how a term is used in conversation and how it is used in the model
is treated as a defect to be fixed, not a translation to be tolerated.

**Story Complete:** `meta.domain-vocabulary.yaml` (authoritative definitions; "inconsistent
usage is a Pass 4 warning"), each universe's `canonical-glossary.yaml`, and the
`commonly_confused` / `do_not_confuse_with` machinery are a ubiquitous language with an
enforcement arm.

**Ramification.** This is the highest-return, lowest-cost item, and it is almost entirely
*already done*. What changes is one citation: `borrowed_vocabulary` gains an eighth entry
naming Evans as the origin. What it explains: the whole "vocabulary-first" posture of the
standards map stops being an unattributed instinct and becomes a named practice with a
literature. **The one thing worth noticing as a genuine finding**, not just a relabelling:
Story Complete has *out-built* typical DDD here. In most shops the ubiquitous language lives
in people's heads and a wiki, and drift is caught by a senior engineer in review, if at all.
Here it is a registry with a validator warning. That is the "persuasion → enforcement" thesis
of `CLAUDE.md` applied to vocabulary — and it is a defensible, demonstrable difference worth
saying out loud in positioning, not just in a glossary comment.

### 2.2 Bounded Context → the universe

**DDD:** an explicit boundary within which a single model — and its ubiquitous language —
applies unambiguously. The same word (`account`, `match`, `signal`) can and does mean
different things in different bounded contexts, and that is correct, not a naming collision
to resolve. A large system is a set of bounded contexts, not one global model.

**Story Complete:** a **universe** is a bounded context. "Match" and "signal" mean specific,
different things inside Career Compass than inside Curse of Strahd; the `tags` set is the
boundary; the glossary line `do_not_confuse_with: repository (a repository may contain
multiple universes)` is a from-scratch re-derivation of *"a repository holds many bounded
contexts."*

**Ramification.** Naming this is free and it *justifies two existing decisions that
otherwise look arbitrary*:
- **Why glossaries are per-universe rather than one global file** — because each is a
  distinct bounded context with its own language, by design, not by oversight. A reviewer
  who asks "shouldn't the vocabulary be unified?" is asking a question DDD already answered:
  no, unifying bounded-context languages is the classic anti-pattern.
- **Where `genre_profile` sits conceptually** — a genre profile (`product-spec`,
  `serialized-drama`) is a **bounded-context type**: the reusable shape a context conforms
  to. That gives the genre-profile system a lineage it currently lacks.

No code, no schema change. Pure legibility, and a prepared answer to a positioning question.

### 2.3 Core Domain / Subdomain distillation → `prominence` + the universe portfolio

**DDD:** not all of a domain is equally worth modelling. Distinguish the **Core Domain**
(the differentiator you must model with the most care and your best people) from
**Supporting** subdomains (necessary but not differentiating) and **Generic** subdomains
(buy or borrow — don't lavish design on them). Spend modelling energy accordingly.

**Story Complete:** this is already latent at two altitudes.
- **Across universes:** Career Compass is flagged as the "primary universe" — the core
  domain. The POCs (Three Pigs, Issue Triage, Requirements Conflict, Plausible) are generic
  subdomains that each exist to exercise exactly one mechanism.
- **Within a universe:** `prominence` (major / moderate / minor) is scene-level distillation
  — "major scenes are pivotal; minor scenes add texture."

**Ramification.** Naming distillation lets you *state a policy you already follow but have
never written down*: authoring depth, adversarial coverage, and Pass 4 review attention
concentrate on the core domain and on `major` scenes; generic subdomains and `minor` scenes
stay deliberately thin. It also gives `docs/research/context-substrate-landscape.md`'s
"positioning note" (curse-of-strahd as the largest universe carrying a silent positioning
cost) a sharper frame: the *largest* universe is a generic subdomain, and the *core* domain
is the one to put in the shop window. Distillation is the vocabulary for that decision.

---

## 3. Tactical DDD — one adoption, the rest explanatory only

### 3.1 Aggregate + consistency boundary → the story over its scenes  *(adopt as framing)*

This is the one tactical pattern worth adopting, because it *names a check Story Complete
already enforces but cannot currently explain.*

**DDD:** an **Aggregate** is a cluster of objects with a single **root**; the root guards
the cluster's **invariants**; external code references the cluster only through the root;
and — the load-bearing part — the aggregate is *the consistency boundary*. Invariants are
enforced at aggregate scope, not globally.

**Story Complete:** read Rule #6 again. A precondition must be satisfiable by "some earlier
scene **in a story containing this scene**." Satisfiability is scoped to the *story*, not to
the universe. That is an aggregate consistency boundary in the exact DDD sense. So:

| DDD | Story Complete |
|---|---|
| Aggregate root | the **story** |
| Members | its `scenes[]` |
| Invariants enforced at the root | satisfiability (Rule #6), INVEST, SPIDR, signal-reaction symmetry — all aggregated at story scope |
| "Reference the aggregate only through its root" | external scenes reach a story's scenes via `scenes[]` / `follows_from`, not by reaching inside |
| Aggregate-to-aggregate communication by published state | `world_effects` → `entry_conditions` between stories |

**Ramification.** This gives a principled answer to a question that otherwise looks like an
implementation accident: *why is precondition satisfiability checked within a story and not
across the whole universe?* Answer: because the story is the consistency boundary, and
cross-boundary continuity travels by published state (`world_effects` → `entry_conditions`),
not by one aggregate reaching into another's scenes. Note this framing also sharpens the
**open** cross-story cycle finding in Goal #17 (circular `follows_from` among stories): in
DDD terms, that is a consistency check missing *between* aggregate roots, which is a
different (and legitimately harder) problem than the within-aggregate checks that already
ship. Adoption cost: zero code. It is a framing that makes the existing scoping decision
legible and tells you which future checks are within-boundary vs. cross-boundary.

### 3.2 Entity vs. Value Object → explanatory lens only  *(do not schematize)*

**DDD:** an **Entity** has identity that persists through state change (a customer is the
same customer after they change their name). A **Value Object** has no identity and is
defined entirely by its attributes (two `£5` amounts are interchangeable).

**Story Complete mapping** — useful for *explaining* the node types to someone who knows
DDD: characters, locations, and objects are Entities (stable IDs, mutable state across
scenes); a typed precondition reference `{ source, outcome }` and a `condition.` read model
are Value-Object-like (defined by their attributes, not an identity).

**Ramification — and why it is § 3.2 not § 2.4.** This is a good teaching analogy and a
**bad schema field.** Formalising "entity vs value object" as node metadata would add a
required distinction with no check that consumes it — ceremony for its own sake, the exact
thing `modelling-standards-map.md` § 5 refuses. Keep it as prose intuition; do not put it in
`meta.schema.yaml`.

### 3.3 Domain Event → already borrowed as *event* (Event Modeling)

`world_change[].sets` is already named an **event** in `borrowed_vocabulary`, sourced to
Event Modeling / Event Storming. DDD is a *second, older* origin for the same concept (a
domain event is "something a domain expert cares that happened"). No new action — worth a
one-line note in the glossary entry that the term has two lineages, so a DDD-literate reader
recognises it too.

### 3.4 Invariant → already borrowed (Design by Contract); DDD says *where* it lives

`rule.` nodes are already named **invariants**, sourced to Meyer's Design by Contract. DDD
adds one useful thing Meyer does not emphasise: invariants are enforced *at the aggregate
root*. Combined with § 3.1, that is a precise statement of Story Complete's model —
`rules_in_effect` attaches invariants to scenes, and the story (the aggregate) is where
cross-scene invariants like satisfiability are actually checked. This reinforces Rule #3
(rules govern objects, declared separately) rather than replacing its citation.

---

## 4. The one new capability — a Context Map across universes

Everything in §§ 2–3 names what already exists. **This is the part that points at something
Story Complete does not have.**

**The gap.** Story Complete runs eight universes plus a self-model that describes the tool
validating all of them — but there is **no typed declaration of the relationships between
universes.** Every connection type in `meta.connection-types.yaml` is a within-universe
narrative edge (`follows_from`, `contrasts_with`, …). The cross-universe layer is empty.

**DDD's Context Map** is exactly the vocabulary for that empty layer. Its catalogue of
inter-context relationships maps cleanly onto relationships Story Complete *already has but
models nowhere*:

| DDD context relationship | Already present in Story Complete as… |
|---|---|
| **Shared Kernel** | `nsm/meta.*` — the schema, vocabulary, connection types every universe depends on. DDD's guidance ("a shared kernel is the highest-coupling relationship; change it only with all owners in the room") is *already* your "backfill across all active universes on a required-field change" rule (Goal #13) — unnamed. |
| **Published Language** | the serialized-universe JSON the engineering lead consumes — a stable, versioned interchange form other contexts read but never author. |
| **Customer–Supplier** | the self-model (`universes/story-complete`) → the tool. The self-model is the customer whose spec the supplier (the validator) must satisfy; drift is the supplier breaking the contract — which is exactly what the self-model INFORM and the required-sequence discipline police. |
| **Conformist** | a consuming product repo that takes the schema as-is with no negotiation (Chronium via `.story-complete.toml`). |
| **Anti-Corruption Layer** | the Continuity harness extracting a foreign implementation's test suite by stable outcome ID; and the reasoning-module `input_contract` / `output_contract` at the determinism boundary. Both translate a foreign artifact into the model's terms so the foreign shape cannot leak in. |

**What naming it would *enable* (not just relabel).** Unlike §§ 2–3, this one has a
buildable payoff, because a context map is *data the validator could compute over*:
- A **shared-kernel change** (new required schema field) could deterministically enumerate
  the downstream contexts that must be re-validated — turning Goal #13's "backfill across
  all active universes" from a checklist item into a graph query.
- A **published-language dependency** between universes could pin one universe's
  `entry_conditions` to another's `world_effects`, extending Rule #6 satisfiability
  *across* the universe boundary for the first time.
- It would be a real, Pass-3-shaped check with a `meta.context-map.yaml` (or a field on the
  `universe.` governance node) as its declaration.

**The cost, the risk, and the decision — stated honestly.**
- **Is cross-universe relationship modelling even in scope?** Today universes are
  deliberately independent. Adding inter-universe edges is a genuine expansion of what the
  graph claims to govern, not a free relabelling. It should not be built until a real need
  exists (a second universe that consumes another's published language, or a shared-kernel
  change whose blast radius is painful to compute by hand).
- **It overlaps two existing candidates and must not duplicate them.** Goal #16 candidate #9
  (the "kinetic layer / node `exposures`" — impact analysis past the repo boundary) and
  candidate #6 (declarative genre profiles as data) are adjacent. A design decision is
  needed on whether the context map is its own layer, folds into #9, or is expressed through
  genre profiles.
- **It must obey § 0.** The context map is *vocabulary + a typed declaration the engine
  reads*, never a format the graph must conform to. `meta.context-map.yaml` is a shape
  catalogue in the § 2.4 SHACL sense, not an import of any DDD tooling (there is none).

This is the item that belongs in the roadmap as a real, sequenced, decision-gated piece of
work. The rest is documentation.

---

## 5. What we deliberately do not adopt

Mirroring `modelling-standards-map.md` § 5 — the non-adoptions are as load-bearing as the
adoptions, because DDD's tactical half is a trap for a tool that is not an OO codebase.

| DDD pattern | Why not |
|---|---|
| **Repository / persistence abstraction** | Presumes a persistence store to hide behind an interface. [ADR 0009](../decisions/0009-the-universe-graph-is-the-directory.md) decided the opposite: the universe graph *is* the directory of markdown files, derived at evaluation time, with no persistent graph state. Importing Repository would contradict a decided architecture, not extend it. |
| **Entity vs. Value Object as schema fields** | A good teaching lens (§ 3.2), a bad required field: it adds a distinction no check consumes. Ceremony without enforcement — the § 5 refusal. |
| **Factories, Domain Services as node types** | Implementation-assembly patterns for an OO runtime. Story Complete has no runtime objects to assemble; the analogues (ingestion, validator passes) are already named and do not gain from the DDD label. |
| **Hexagonal / ports-and-adapters, CQRS event-sourcing infrastructure** | Frequently travel with DDD but are *implementation architecture*, not domain vocabulary. The one genuinely useful idea in that cluster — a translation boundary protecting the model from foreign input — Story Complete already has as the determinism boundary and the reasoning-module contracts (§ 4, Anti-Corruption Layer). Take the concept; leave the infrastructure. |
| **DDD as an internal-model conformance target** | The § 0 rule, restated: the graph must never have to *be* "valid DDD." The risk is low precisely because there is no such artifact — which is the reason DDD is safe to borrow deeply from, and also the reason there is nothing here to conform to. |

---

## 6. Ramifications for the documentation-first workflow

`CLAUDE.md`'s required sequence (BUSINESS-RULES → self-model → meta → fixture → code) applies
only to **validator capability changes**. Sorting the items above by that test is itself a
ramification worth stating, because it tells you what is a five-minute edit and what is a
project:

- **Tiers 1–2 (§§ 2, 3.1, 3.3, 3.4) are prose and vocabulary only.** No BR, no schema, no
  fixture. They touch `borrowed_vocabulary` in the self-model glossary, a note or § in
  `modelling-standards-map.md`, and at most a one-line reinforcement of Rules #3/#6 in
  `CLAUDE.md`. The self-model's *glossary* changes; the self-model's *checks* do not, so the
  full required sequence is not triggered.
- **Tier 3 (§ 4, the context map) is a real validator capability change** and *does* trigger
  the full sequence: a BR ID for the cross-universe relationship check, a self-model node
  describing it, a `meta.context-map.yaml` (or `universe.`-node field) plus a new connection
  type in `meta.connection-types.yaml`, a fixture, then code. It is correctly the *last*
  thing done and the *first* thing that needs a design decision.

**Open decisions this document surfaces** (carried into the roadmap goal, not resolved here):
1. Is inter-universe relationship modelling in scope at all, and if so, on what trigger?
2. If yes, does the context map stand alone, fold into Goal #16 candidate #9 (kinetic
   layer / `exposures`), or express through genre profiles (candidate #6)?
3. `meta.context-map.yaml` vs. a field on the `universe.` governance node.

---

## 7. What to do next

Ranked, mirroring `modelling-standards-map.md` § 6. Only the first two are unconditional.

1. **Fold DDD into the standards map.** Add a strategic-DDD subsection to
   `modelling-standards-map.md` (Ubiquitous Language as the source of its own conclusion #1;
   Bounded Context, Aggregate, Core-Domain distillation), and note it under § 5 that DDD's
   *tactical* half is deliberately not adopted. Closes the gap that this document exists to
   fill.
2. **Add four terms to `borrowed_vocabulary`** in
   `universes/story-complete/canonical-glossary.yaml`: *ubiquitous language* → the glossary +
   `meta.domain-vocabulary.yaml`; *bounded context* → the universe; *aggregate* → the story
   over its scenes; *context map* → the (planned) cross-universe relationship layer. Each with
   origin and mapped field, exactly like the existing seven. Zero code.
3. **Roadmap Goal #18** — carries the § 4 context-map capability as decision-gated work and
   the §§ 2–3 vocabulary items as cheap wins. Created alongside this document.
4. **Nothing structural until the § 6 open decisions are answered.** The context map is a
   lever; a lever pulled before a second universe needs to consume another's published
   language moves nothing.
