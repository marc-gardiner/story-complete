# Web Ontology Language (OWL): Where It Fits, and Where It Cannot

**Date:** 2026-08-03
**Question:** The folder structure is the ontology (ADR 0009). OWL is *the* standard
ontology language. Should Story Complete adopt it — as internal representation, as an
export target, or as vocabulary — and where would it actively hurt?
**Companions:** [`modelling-standards-map.md`](modelling-standards-map.md) § 5 already
recorded the one-line verdict ("RDF / OWL as internal representation — no"). This note
does the work that one line stood in for, and reaches the same place by a longer road that
also finds the two narrow things OWL *is* good for here.
[`shacl-fit.md`](shacl-fit.md) examines SHACL — the **closer analogue** to what our
validator already is (validation, not entailment) — and distils, against `VISION.md`, the
three insights the OWL/SHACL family is actually load-bearing for. Read that note for the
"what must we borrow, given the vision" synthesis; this note is the OWL half of the fork.

> **Sourcing note.** Standards are cited by body and originator (W3C, named authors), not
> by URL. The external links at the foot are for this note's authors; verify them before
> any external publication.

---

## 0. The verdict up front

**OWL is not the internal model, and the reason is sharper than "we prefer markdown."
Story Complete is closed-world by construction; OWL is open-world by definition. They are
opposite stances on the same question, and ours is load-bearing — it is the thing ADR 0002
is named after.** Adopting OWL as the substrate would not add a capability; it would
invert a decision the architecture is built on.

Three conclusions, in priority order:

1. **The OWA/CWA axis is the highest-return thing OWL gives us, and it is free.** The
   single most clarifying sentence available for explaining what our validator *is* comes
   straight out of the OWL-vs-SHACL debate: *we are a shape checker, not a reasoner.* That
   sharpens the SHACL framing already adopted in `modelling-standards-map.md` § 2.4 and it
   answers a question skeptical technical buyers actually ask. Vocabulary, not code.
2. **OWL/RDF is an export target, on demand only** — filed exactly where ReqIF, SCXML and
   OSLC already sit (§ 4 of the companion). Build a Turtle/RDF projection when, and only
   when, a buyer who lives in a knowledge-graph stack names it. Never speculatively, and
   never as the thing the author edits.
3. **One idea is worth genuinely watching:** a *bounded, forward-chaining* entailment
   (OWL 2 RL shaped) is deterministic and polynomial, so — unlike full OWL DL — it would
   not automatically violate the determinism boundary (Rule #1). It is still not needed
   today. Recorded in § 6 as a watch item, not a plan.

**The rule that governs all three is the companion's rule, unchanged:** standards are
**export targets and vocabulary, never the internal model.** The moment the graph has to
*be* valid OWL, we inherit description logic's ceiling, its tooling gravity, and its
open-world semantics — and markdown-with-frontmatter stops being hand-editable, which is
the exact failure that killed Model-Driven Development.

---

## 1. What OWL actually is (so the comparison is honest)

OWL 2 is a W3C knowledge-representation language built on RDF and grounded in **description
logic** — a decidable fragment of first-order logic. Its purpose is not to *validate* a
graph but to *reason over* one: given asserted facts, a **reasoner** derives new facts by
logical entailment. The standard reasoning tasks are **consistency** (are the axioms
mutually satisfiable?), **classification / subsumption** (is class A necessarily a subclass
of B?), and **instance checking** (does this individual necessarily belong to that class?).

Two properties of OWL matter more than any feature, because they are the ones that collide
with this architecture:

- **Open-World Assumption (OWA).** Absence of a fact means *unknown*, not *false*. `:Mary
  :hasChild :John` does not entail that Mary has only one child — it entails nothing about
  her other children. You must state a closure axiom (`owl:maxCardinality`,
  `owl:AllDifferent`) to make absence mean anything.
- **No Unique Name Assumption.** Two identifiers may denote the same individual unless you
  assert otherwise. A reasoner is free to infer `sameAs`.

OWL 2 ships three **profiles** — syntactic fragments that trade expressivity for tractable
reasoning: **EL** (large class hierarchies, PTIME), **QL** (query answering over large
instance data, reducible to SQL), **RL** (rule-style forward chaining over triples, PTIME,
implementable as a deterministic materialisation). Full **OWL 2 DL** is decidable but
worst-case intractable; **OWL Full** is undecidable.

---

## 2. The concept map — where the analogy holds

Story Complete already *is* a lightweight ontology; the folder structure is its schema
(ADR 0009). So the pieces line up, and it is worth being precise about how far:

| Story Complete | OWL / DL analogue | How exact |
|---|---|---|
| `meta.schema.yaml`, `meta.connection-types.yaml` | **TBox** — the terminology: classes, properties, their axioms | Close. Our node types are classes; our connection types are object properties. |
| Node files (`scene.*`, `character.*`, …) | **ABox** — assertions about individuals | Close. Each node is an individual with typed relations. |
| `follows_from`, `contrasts_with`, `rules_in_effect` | **Object properties** | Partial. Ours carry *integrity rules* the DL analogue lacks (see § 3). |
| The validator (Passes 1–3) | A **SHACL shape engine**, *not* an OWL reasoner | Exact — and the distinction is the whole point (§ 3). |
| `contradicts` connection | `owl:disjointWith` inconsistency | Rhymes, differs decisively (§ 3.2). |
| Rule #6 path satisfiability | Planning / model-checking (PDDL, TLA+) | Not DL at all — companion § 1 already established this. |

The map is good enough that a reviewer *will* say "this is just an OWL ontology," the same
way § 1 of the companion warns they will say "this is just extended UML." The answer is the
same shape: structurally overlapping, categorically different — and here the category
difference has a one-word name.

---

## 3. Where the analogy breaks — and why the break is a feature

### 3.1 Validation vs. entailment (the load-bearing difference)

An OWL reasoner **adds** facts: it takes what you asserted and computes what must also be
true. Story Complete's validator **rejects**: it takes what you asserted and computes
whether any declared shape is violated. These are not two flavours of the same operation;
they run in opposite directions.

This is exactly the **OWL-vs-SHACL** distinction, and the field has already had this
argument. SHACL validates a graph against declared shapes under a (largely) closed world;
OWL infers over an open world. `modelling-standards-map.md` § 2.4 already chose SHACL's
*concept* as the lineage for Passes 1–3. This note simply names the fork in the road that
choice was standing at: **we took the closed-world branch, and OWL is the open-world one.**
The SHACL branch — the one we are actually on — is examined in its own note
([`shacl-fit.md`](shacl-fit.md)); it is the closer mirror and the one that carries the
must-borrow synthesis.

### 3.2 Absence is not approval — the CWA is an ADR, not a default

ADR 0002 ("Absence is not approval") is, restated in OWL's vocabulary, a **rejection of the
Open-World Assumption for the governance layer**. When the engine fails to read a file, that
silence is a *loud failure* (BR-S18), not a missing-but-possibly-true fact. An unsatisfied
precondition is an *orphaned scene the build fails on* (Rule #6), not an assertion the
reasoner leaves open pending more data.

Under OWA, an orphaned scene is not an error — it is simply a guard whose producer has not
yet been asserted, and *might* be, somewhere, later. That is precisely the semantics the
Enforcement Principle (CLAUDE.md) is built to deny. The spine has to be **non-overridable**,
which means the world has to be **closed**: everything not produced is absent, and absence
is caught. Adopting OWL's semantics wholesale would re-open the world and dissolve the
guarantee.

### 3.3 `contradicts` is a human hand-off, not a derived inconsistency

In OWL, disjoint classes plus a shared individual is an inconsistency the reasoner *derives
and reports automatically*. Story Complete's `contradicts` looks similar — two scenes whose
outcomes cannot both hold — but its meaning is deliberately different: it is a **flagged,
merge-blocking design decision that a human must resolve** (Rule #4, ADR handling). We do
not want the tool to silently pick a consistent model; we want it to stop the build and make
someone choose. A reasoner's job is to resolve; ours is to refuse to.

### 3.4 Connection types carry integrity rules a role axiom cannot

`follows_from` is not just an object property. Its `integrity_rule` in
`meta.connection-types.yaml` says the referenced node's `world_change` must *produce* this
node's `preconditions`, and the checker verifies that **across the path**. That is a
satisfiability question over a plan (companion § 1), not a subsumption question over a class
hierarchy. DL can state that A relates to B; it cannot ask whether B's postcondition can
reach A's guard through some upstream chain. Different logic, different tool.

---

## 4. What adopting OWL internally would cost (reaffirming companion § 5)

Nothing here is new; it is the one-liner expanded so it can be cited on its own:

| If we made the graph *be* OWL | We inherit |
|---|---|
| Triples + IRIs as the substrate | Markdown-with-frontmatter stops being hand-editable — the MDD maintainability failure, imported. |
| A reasoner in the core | Open-world semantics, in direct tension with ADR 0002; and, for full DL, worst-case-intractable inference where we currently have deterministic PTIME checks. |
| The DL expressivity envelope | Description logic's ceiling: we can say only what the fragment lets us say, and Rule #6 sits outside it anyway. |
| The semantic-web tool stack | Its tooling gravity, from an ecosystem we do not sell into. |
| OWA everywhere | Every governance guarantee restated as a closure axiom, or lost. |

The determinism boundary (Rule #1) deserves a specific note: full OWL DL entailment is not
something you can drop *outside* a registered reasoning module and still call the core
deterministic — the reasoner *is* nondeterministic-flavoured inference. **The one exception
is OWL 2 RL**, whose forward-chaining materialisation is deterministic and polynomial. That
is the seam § 6 keeps open.

---

## 5. What genuinely fits (narrow, and mostly free)

1. **Vocabulary / positioning (do now, no code).** Adopt the OWA/CWA framing as a prepared
   answer, next to the "isn't this just UML?" paragraph the companion already drafted:

   > OWL is an open-world reasoner: it infers new facts and treats anything unstated as
   > merely unknown. Story Complete is the closed-world dual: it validates against declared
   > shapes and treats anything unproduced as absent — and failing. We are SHACL's side of
   > that fork, not OWL's, and that is a design commitment (ADR 0002), not a missing
   > feature.

   This costs one paragraph and pre-empts the "why not just use OWL?" question from any
   technical evaluator who has met the semantic web.

2. **OWL/RDF export, on demand only.** `serialize._build_edges` already materialises typed
   export edges for the serialized artifact. A Turtle/RDF-OWL projection of a universe is a
   plausible *output format* for a buyer whose world is knowledge graphs — filed exactly
   beside ReqIF and OSLC in companion § 4: an adoption lever, pulled when someone is standing
   on it, regenerated from the graph and never edited by hand. Building it speculatively
   moves nothing.

---

## 6. Watch item (not a plan)

**Bounded OWL 2 RL entailment as an optional, registered reasoning module.** Because RL is
deterministic forward chaining in PTIME, a *fragment* of it could, in principle, live inside
the deterministic core without breaching Rule #1 — for example, materialising transitive
`follows_from` closure or simple disjointness checks the current checks approximate. Two
reasons it stays a watch item and not a plan:

- The closed-world checks already catch the violation classes we care about; RL entailment
  would add inference we have no consumer for.
- Any such module must be registered in `meta.reasoning-modules.yaml` with an eval, or it
  is a determinism-boundary violation regardless of how tractable it is.

Revisit only if a concrete capability wants typed-edge *inference* (not traversal — ADR 0009
already reserved traversal) that the deterministic path checks cannot express.

---

## 7. What to do next

1. **Positioning paragraph** — add § 5.1's OWA/CWA answer alongside the UML answer in
   `docs/README.md` / `docs/SALES-FUNNEL.md`, wherever companion § 3's positioning block
   lands. One prepared answer, not an improvised one per conversation.
2. **Nothing else until a buyer asks.** OWL/RDF export is a lever (§ 5.2); the RL module is a
   watch item (§ 6). Neither is built before someone names the need.

---

## Sources

- [OWL 2 Web Ontology Language Primer (Second Edition) — W3C](https://www.w3.org/TR/owl2-primer/)
- [OWL 2 Web Ontology Language Profiles (Second Edition) — W3C](https://www.w3.org/TR/owl2-profiles/)
- [OWL — W3C Semantic Web Standards](https://www.w3.org/OWL/)
- [Unique name assumption — Wikipedia](https://en.wikipedia.org/wiki/Unique_name_assumption)
- [Open World vs Closed World: Modeling OWL and SHACL Semantics — V. Pavlyshyn](https://volodymyrpavlyshyn.medium.com/open-world-vs-closed-world-modeling-owl-and-shacl-semantics-in-agda-f4601229630b)
- [OWL 2 Profiles: An Introduction to Lightweight Ontology Languages — Springer](https://link.springer.com/chapter/10.1007/978-3-642-33158-9_4)
