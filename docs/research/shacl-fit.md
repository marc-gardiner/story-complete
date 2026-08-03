# SHACL: The Closer Analogue, and What the Vision *Must* Borrow

**Date:** 2026-08-03
**Question:** OWL was the wrong mirror (see companion). SHACL — the W3C Shapes
Constraint Language — is the closer one: it *validates* a graph against declared shapes
rather than *reasoning* over it, which is what Passes 1–3 already do. Given
[`VISION.md`](../VISION.md), which insights from the OWL/SHACL family are **load-bearing**
— the ones a claim in the vision is weaker or indefensible without — and which are merely
available?
**Companions:** [`web-ontology-language-fit.md`](web-ontology-language-fit.md) (the OWL
half of the fork); [`modelling-standards-map.md`](modelling-standards-map.md) § 2.4, which
first named SHACL as the lineage of Passes 1–3, and § 5, whose rule governs this note too.

> **Sourcing note.** Standards are cited by body and originator (W3C, named authors), not
> by URL. The external links at the foot are for this note's authors; verify them before
> any external publication.

---

## 0. The verdict up front

**SHACL is the correct mirror for what Story Complete's validator already is — and that is
exactly why it is not a decision to adopt anything. We are not RDF-native, so SHACL-as-
substrate fails for the same reason OWL-as-substrate does (§ 4). Its value is not a feature
to build; it is a lineage to claim and a vocabulary that makes three claims already in the
vision defensible instead of improvised.**

The governing rule is unchanged from `modelling-standards-map.md` § 5: **standards are
export targets and vocabulary, never the internal model.** SHACL earns two of those three
slots — vocabulary (now) and validation-report export (on demand) — and none of the third.

Applying one test — *an insight is a **must-borrow** only if a load-bearing passage in
`VISION.md` is weaker without it* — the OWL/SHACL family yields exactly three, ranked:

1. **From SHACL — the validation report is the product; name its lineage.** (Free. Defends
   the category claim and the paid gate.)
2. **From OWL, by inversion — closed-world is the moat's precondition; state it as a
   commitment.** (Free. Defends the moat.)
3. **From OWL, with teeth — consistency-checking is the name and prior art for
   moat-condition #2.** (The only one that changes what we *build*, not just what we *say*.)

Everything else OWL or SHACL offers is optional, and § 4 records what we must *not* take.

---

## 1. What SHACL is (so the mirror is honest)

SHACL (W3C Recommendation, 2017) validates an RDF data graph against **shapes**. A **node
shape** targets a class of individuals; **property shapes** hung off it declare constraints
— cardinality, datatype, value range, pattern, "points at a node of that kind." A
validation engine runs the shapes and emits a **validation report**: a list of violations,
each naming the offending node, the constraint broken, and a **severity**
(`sh:Violation` / `sh:Warning` / `sh:Info`). SHACL-SPARQL expresses custom constraints
beyond the built-ins.

The one sentence that matters: **SHACL validates the graph as given; it does not infer.**
It adds no facts and treats the data as complete for the purpose of the check. That is the
opposite of OWL — and it is the *same* stance as our validator. The concept map is tight:

| Story Complete | SHACL |
|---|---|
| `meta.schema.yaml` node-type rules | node shapes + property shapes |
| A single BR (id, condition, severity) | a constraint component with `sh:severity` |
| Passes 1–3 output | the validation report |
| INFORM / WARN / BLOCK | `sh:Info` / `sh:Warning` / `sh:Violation` |
| `stub` / `draft` skip logic | shape targeting / deactivation |

A reviewer *will* say "this is just a SHACL shape graph," exactly as § 1 of the modelling-
standards map warns they will say "extended UML." The honest answer is the same shape:
structurally overlapping, categorically different — and here the difference is that Rule #6
path-satisfiability is **not** SHACL (§ 4).

---

## 2. The three must-borrows, each against a line of the vision

### Must-borrow #1 — SHACL: the validation report *is* the product, so claim its lineage

The paid gate the vision is built around **is** a SHACL validation report. The continuity
report (VISION.md "Why the continuity report is the right paid gate"), the category claim
"a **system ontology tool** … machine-checkable" (VISION.md "The Category Claim"), and the
freemium rule "any server-side token consumption is a paid feature" all describe **a shape
engine emitting a severity-tagged report**. `docs/BUSINESS-RULES.md` is a shape catalogue;
Passes 1–3 are the shape engine; the continuity report is the report.

**Why it is a must, not a nice-to-have.** The vision does not merely want a working tool;
it wants **citation, not awareness** — "be the reference, not the summary" (VISION.md
"Public Presence Strategy") — and it stakes the category explicitly as *system ontology
tool*. A bare "ontology" claim invites "so it's just OWL?" and files us under the dead
modelling-tool category the standards map spent § 3 escaping. Borrowing SHACL's frame — *the
BR catalogue is a shape catalogue, the validator is a shape engine, the continuity report is
a validation report* — gives the ontology claim a **W3C Recommendation's spine** instead of
pretension. It costs one paragraph and it is the lineage of the exact artifact we sell.

### Must-borrow #2 — OWL, by inversion: closed-world is the moat's precondition

The moat is "divergence becomes a deterministic, catchable violation instead of something a
reviewer might notice" (VISION.md "The Moat"; CLAUDE.md Enforcement Principle). That
guarantee **exists only in a closed world.** OWL's Open-World Assumption is the thing that
would dissolve it: under OWA an orphaned scene is not a defect but a guard whose producer
"might be asserted later" — precisely the "maybe it's fine" the architecture forbids.

So the insight we must borrow from OWL is the one borrowed by **rejecting it out loud**:
name the OWA/CWA axis and plant the flag on the closed-world side. That is what ADR 0002
("absence is not approval") already *is*, unnamed. This is a must because **moat-condition
#1 — the graph must *catch* the override — cannot be left implicit.** The first time a buyer
or a competitor asks "why not open-world reasoning?", the answer has to be ready: *because
open-world cannot fail a build, and failing the build is the product.*

### Must-borrow #3 — OWL, with teeth: consistency-checking names moat-condition #2

This is the only insight here that changes what we would **build**. The vision says the moat
holds only if the symbolic core becomes **stronger than reachability checking** — "a solver
that finds one they did not [notice]" (VISION.md "The two conditions the moat depends on",
condition 2). That capability already has a name in the OWL family: **consistency checking /
entailment** — a reasoner deriving that two asserted facts cannot co-hold, which the author
never stated.

Today `contradicts` only records a contradiction the author *already saw* — the vision names
this the weaker kernel in the same breath. The must-borrow is therefore twofold:

- **Vocabulary:** OWL's reasoning-task taxonomy (**consistency, subsumption, entailment**)
  is the precise language for what "stronger than reachability" means, and it belongs on
  ROADMAP Goal #16 (derived contradiction detection) so the target is named, not gestured
  at.
- **Mechanism:** **OWL 2 RL** specifically. Its forward-chaining materialisation is
  deterministic and polynomial, so — unlike full OWL DL — a bounded RL-shaped entailment can
  live *inside* the determinism boundary (Rule #1: "LLM proposes, symbolic core disposes")
  without breaching it. OWL is the prior art for the exact kernel the vision calls the moat;
  RL is the profile that fits the constraint the moat is built under.

This stays a **watch item, not a plan** (carried over from the OWL note § 6): it must be a
registered module in `meta.reasoning-modules.yaml` with an eval, and it is built only when a
concrete capability wants derived inference the closed-world checks cannot express.

---

## 3. A secondary, confirmatory borrow (not load-bearing)

**TBox/ABox separation** — schema apart from instances. Rule #3 ("rules govern objects, not
the reverse") already enforces it: invariants are declared separately from the things they
constrain, or they are not invariants. The "graph as multi-purpose contract" (five layers)
leans on it. Borrowing the OWL/DL vocabulary (TBox = `meta.schema.yaml` +
`meta.connection-types.yaml`; ABox = the node files) only makes the *system ontology tool*
claim precise. It defends nothing that is currently exposed, so it is confirmatory, not a
must.

---

## 4. What the vision forbids us from borrowing

Keeping "must" honest means naming what fails the test outright:

| Tempting to take | Why the vision forbids it |
|---|---|
| **RDF triples / IRIs as source of truth** | "The format is the engine. It is never the interface" (VISION.md "Authoring Surface") and hand-editable markdown — the MDD maintainability failure, re-imported. |
| **Full OWL DL reasoning in the core** | Worst-case intractable; breaches Rule #1 unless fenced into a registered module. Only the RL fragment survives (must-borrow #3). |
| **OWA semantics anywhere in governance** | Directly dissolves the moat (must-borrow #2). |
| **SHACL / OWL as the *internal* model** | `modelling-standards-map.md` § 5: taking the substrate means triples, IRIs, and a reasoner, and the graph stops being hand-editable. We take the *concept*, never the substrate. |
| **Rule #6 recast as a SHACL shape** | Path-satisfiability is a reachability question over a plan (planning / model-checking — PDDL, TLA+), not a shape constraint. SHACL can shape a node; it cannot ask whether an upstream postcondition can reach this guard. |

---

## 5. What to do next

1. **One positioning block, three sentences** — fold must-borrows #1 and #2 into the
   positioning answer the standards map § 3 already stages for `docs/README.md` /
   `docs/SALES-FUNNEL.md`: the SHACL report-lineage sentence and the closed-world-dual
   sentence, beside the existing "isn't this just UML?" answer. Free, and it retires three
   improvised answers.
2. **Name the kernel on the roadmap** — record must-borrow #3's vocabulary (consistency /
   entailment; OWL 2 RL as the deterministic path) against ROADMAP Goal #16, so the moat's
   second condition has a name and a prior art, not a gesture.
3. **Nothing built until a buyer or a capability asks.** SHACL-report export is a lever
   (pull it when a knowledge-graph buyer names it); the RL module is a watch item. Neither
   precedes the need.

---

## Sources

- [Shapes Constraint Language (SHACL) — W3C Recommendation](https://www.w3.org/TR/shacl/)
- [SHACL Advanced Features / SHACL-SPARQL — W3C](https://www.w3.org/TR/shacl-af/)
- [OWL 2 Web Ontology Language Profiles (Second Edition) — W3C](https://www.w3.org/TR/owl2-profiles/)
- [Open World vs Closed World: Modeling OWL and SHACL Semantics — V. Pavlyshyn](https://volodymyrpavlyshyn.medium.com/open-world-vs-closed-world-modeling-owl-and-shacl-semantics-in-agda-f4601229630b)
- [Using the Shapes Constraint Language for modelling regulatory requirements — arXiv 2309.02723](https://arxiv.org/pdf/2309.02723)
