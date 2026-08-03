# Modelling Standards: Vocabulary, Positioning, and Interop

**Date:** 2026-07-18
**Question:** Have we built extended UML with prose attached? What existing modelling
standards should Story Complete borrow from, and in what order?
**Companion:** [`spec-harness-state-of-the-art.md`](spec-harness-state-of-the-art.md) § 6
already answers the Model-Driven Development critique. This document answers the narrower
question that sits underneath it — *which standards, for what purpose, when*.

> **Sourcing note.** Standards are cited by body and originator (W3C, OMG, OASIS, named
> authors), not by URL. Verify links before any external publication.

---

## 0. The verdict up front

**No, it is not extended UML — but a skeptical buyer will say it is, and that is a
positioning problem, not a design problem.**

Three conclusions, in priority order:

1. **Vocabulary first.** Story Complete has independently reinvented four concepts that
   already have durable names — contracts, guards, events, and shapes. Adopting those
   names costs nothing, imports decades of legitimacy, and immediately makes the
   architecture legible to people who have never read a line of this repo. This is the
   highest-return work in the document and none of it requires code.
2. **Positioning second.** The category the buyer files us under is decided in the first
   sentence. "Typed narrative graph" files us under *modelling tool* — a category that
   died in software in the 2000s and stays dead. "Conformance harness / test oracle"
   files us under *CI*, which is alive, budgeted, and adjacent to where the pain is.
3. **Interop last, and only on demand.** Export formats (Gherkin, ReqIF, SCXML) are
   adoption levers to be pulled when a specific buyer needs one. None is worth building
   speculatively, and none belongs in the internal representation.

**The rule that governs all three:** standards are **export targets and vocabulary,
never the internal model**. The moment the graph has to *be* valid SysML or valid RDF,
we inherit that standard's ceiling and its tooling gravity, and § 6's MDD defence stops
being true.

---

## 1. Is it extended UML?

Structurally there is real overlap and it is dishonest to pretend otherwise. Typed nodes,
typed edges, guard conditions, state transitions, and stereotyped relationships are all
inside UML's expressive range. A reviewer who sees `scene` → `world_change` →
`precondition` and calls it a state machine with stereotypes is not wrong about the
notation.

The difference is not notation. It is **direction of proof**.

| | UML / MDD | Story Complete |
|---|---|---|
| What the model is for | A **source** — elaborated forward into an implementation | An **oracle** — checks an implementation it did not produce |
| Who writes the artifact | The tool, by generation | An AI harness, freely, by any means |
| Failure mode it fights | Ambiguous handoff between humans | Knowledge conflict — a model reverting to training priors |
| Round-trip | Required, never worked | Refused by design |

Two things in the model have no UML expression at all:

- **The scene *is* the fixture** (Rule #2). UML has no concept of a model element being
  its own test oracle. The whole class of "spec and test drift apart" bugs is not a bug
  UML can have, because UML never claimed the two were one object.
- **Precondition satisfiability along a narrative path** (Rule #6). Asking whether every
  guard is producible by some upstream transition is a reachability question over a
  plan. That is planning and model-checking territory (PDDL, TLA+, Alloy), not class
  diagrams. UML can *draw* the constraint; it cannot ask whether the constraint is
  satisfiable.

**So: structurally overlapping, categorically different.** The overlap is real enough
that the objection will be raised, which is why § 2 and § 3 matter more than § 4.

---

## 2. Vocabulary — adopt these words now

Each of these names something we already do. Adopting the established term costs one
edit and buys instant recognition from a reader who has met the concept elsewhere.

### 2.1 Design by Contract → Rules #3 and #6

Bertrand Meyer's precondition / postcondition / invariant triad (Eiffel, 1986) *is* what
`preconditions`, `world_change`, and `rule.assertion` are. Say so explicitly:

- `preconditions` — the **precondition** (guard)
- `world_change` — the **postcondition** (transition output)
- `rule` nodes — **invariants** that hold across the scenes they govern

This is the single highest-value word swap available. It reframes Rule #6 from a bespoke
narrative constraint into forty years of established practice, and it explains Rule #3
(rules govern objects, not the reverse) in one line: *invariants are declared separately
from the things they constrain, or they are not invariants*.

### 2.2 Guard → `preconditions`, and statechart → the scene graph

Harel's statecharts (1987) and the W3C's SCXML give us **guard** for a boolean condition
on a transition. "Guard" is precise, universally understood, and already used informally
in `CLAUDE.md` ("`preconditions` are the guard conditions"). Promote it to the canonical
glossary.

### 2.3 Event → `world_change`, read model → world state

Event Modeling (Adam Dymitruk) and Event Storming (Alberto Brandolini) are the framings
that land instantly with modern product and engineering teams — far more so than "state
machine". The mapping is clean:

- `world_change[].sets` — an **event** the scene emits
- `condition.` nodes — a **read model** downstream scenes query
- `follows_from` — causal ordering over the event stream

This is the best **pitch** vocabulary in the document. When explaining the product to a
product manager or a staff engineer, lead here.

### 2.4 Shapes → the BR catalogue

W3C SHACL (Shapes Constraint Language, a Recommendation) validates a graph against
declared shape constraints. That is structurally what Passes 1–3 do: `docs/BUSINESS-RULES.md`
is a shape catalogue and the validator is a shape engine. Naming the pattern gives the
validator a recognised lineage without adopting RDF, triples, or any SHACL tooling.

### 2.5 EARS → `rule.assertion` phrasing

EARS (Easy Approach to Requirements Syntax; Mavin et al., Rolls-Royce) constrains
requirement sentences to a small set of testable templates. Two reasons to adopt it for
rule assertions specifically: it makes NFR text mechanically checkable, and per
[`spec-harness-state-of-the-art.md`](spec-harness-state-of-the-art.md) § 2, Kiro has
already trained the buyer on it. Using a notation the buyer has met at AWS is free
familiarity.

### 2.6 C4 → the Architecture Continuity arm

Simon Brown's C4 gives the Architecture arm its altitude vocabulary (context, container,
component, code). Worth settling *before* that arm is built, so the arm knows which level
`object.depends_on` is claiming to constrain.

---

## 3. Positioning — the category we are filed under

The first sentence decides the category, and the category decides whether the buyer's
next thought is "we have budget for that" or "we tried that in 2004".

**Do not lead with:** typed graph · narrative state machine · ontology · model · nodes
and edges · universes. Every one of these files us under *modelling tool*. That category
is dead in software, and § 6's MDD ghost is exactly the ghost it summons.

**Lead with:** *a conformance harness that fails the build when the implementation stops
matching the spec.* Then: continuity report, test oracle, CI gate, merge gate, drift
detection. These are live categories with existing budget lines.

The internal vocabulary (universes, scenes, characters) is a genuine asset for
**authoring** — it is what makes the spec readable by non-engineers — and a genuine
liability for **selling**, where it reads as whimsy attached to a modelling tool. These
are two audiences and they need two vocabularies. That is not inconsistency; it is the
difference between the authoring surface and the value proposition.

**The three-sentence position:**

> AI harnesses generate code that quietly diverges from the spec it was given, and
> nobody finds out until staging. Story Complete makes the spec a typed graph the
> validator can compute over, so divergence becomes a deterministic, catchable
> violation instead of something a reviewer might notice. The build fails on the
> divergence; that is the whole product.

Note the ordering: **problem → mechanism → outcome**. The graph appears in sentence two
as the mechanism, never in sentence one as the identity.

**The prepared answer to "isn't this just UML?"** — one paragraph, § 1's table
compressed:

> UML was a source you elaborated into code, and the round-trip never worked. This is
> the opposite direction: it never generates anything, it checks artifacts it did not
> produce. And it does two things UML cannot — the spec node *is* the test fixture, so
> they cannot drift apart, and the validator asks whether a precondition is reachable at
> all, which is a satisfiability question, not a diagram.

---

## 4. Interop — export targets, on demand only

Ranked by adoption payoff. **None of these is worth building speculatively.**

| Standard | Body | Maps to | When to build |
|---|---|---|---|
| **Gherkin** | Cucumber ecosystem | `## Setup` → Given, `## Interaction` → When, `## Expected Outcomes` → Then; outcome IDs → scenario tags | Already planned (`VISION.md` § Gherkin export). Highest legibility per unit of effort — it makes the spec executable in a runner every QA org already has, and it is the single best answer to "is this a modelling tool?" Build when the pilot has a test suite to compare against |
| **ReqIF** | OMG | Requirements interchange with DOORS / Polarion / Jama | Only if the pilot employer runs an ALM chain. Absence of an import path kills tools at procurement more often than missing features do |
| **SCXML** | W3C | Scenes as transitions with guards — the graph *is* a statechart | Speculative. Real payoff is a model-checking path (unreachable states, deadlock) that would strengthen the symbolic core |

**On Gherkin and Principle #1.** `docs/PRINCIPLES.md` § 1 says "no separate Gherkin
file" — and that stands. The distinction is that a *generated, non-authoritative* export
is not a second document: it is a projection, regenerated from the graph, never edited by
hand. If anyone ever edits the exported feature file, the principle has been violated and
the export should be deleted rather than reconciled.

---

## 5. What we deliberately do not adopt

| Standard | Why not |
|---|---|
| **UML profile / MOF metamodel** | Inherits the dead category wholesale for zero capability gain. The overlap in § 1 is a fact to explain, not an alignment to pursue |
| **SysML v2 / KerML** | The closest genuine formal analogue — requirements, constraints, and state machines in one textual notation, and worth reading for vocabulary. But its ecosystem is aerospace and defence; adopting the format means adopting tooling gravity from an industry we do not sell to |
| **ArchiMate** | Enterprise architecture altitude. Wrong layer; the motivation-layer overlap is superficial |
| **OSLC** | Linked-data lifecycle interop (OASIS). Real, but strictly demand-driven — build when a customer names it, never before |
| **RDF / OWL as internal representation** | § 2.4 takes SHACL's *concept*. Taking its substrate means triples, IRIs, and a reasoner, and markdown-with-frontmatter stops being hand-editable — which is the exact maintainability failure that killed MDD. Examined in full in [`web-ontology-language-fit.md`](web-ontology-language-fit.md): the deeper reason is that OWL is open-world and Story Complete is closed-world by design (ADR 0002) — opposite stances, not a substrate preference |

---

## 6. What to do next

1. ~~**Canonical glossary**~~ — **done.** `borrowed_vocabulary` in
   `universes/story-complete/canonical-glossary.yaml` carries all seven terms, each with
   its origin and the field it maps to.
   *Correction to an earlier draft of this document:* BR-S17 does **not** enforce this
   file. BR-S17 governs `enum_enforcement` in `meta.schema.yaml` — declared enum
   vocabularies like tags and `story_type`. The canonical glossary is read by authors and
   skills, not by the validator; nothing in `nsm/` parses it. It is authoritative by
   convention, which is the same standing the rest of the glossary has always had. If
   that is not enough, the honest fix is a Pass 3 prose-vocabulary check — a real piece
   of work, not a claim to make in passing.
2. ~~**Design by Contract framing**~~ — **done**, in `CLAUDE.md` Rules #3 and #6.
   *Correction:* an earlier draft named `docs/PRINCIPLES.md`. The two rules live in
   CLAUDE.md's Non-Negotiable Rules; PRINCIPLES.md's numbered items are a different list.
3. **Positioning block** — put § 3's three-sentence position and the UML answer into
   `docs/README.md` and `docs/SALES-FUNNEL.md`, so there is one prepared answer rather
   than an improvised one per conversation. **Still open.**
4. **Nothing else until a buyer asks.** The export formats in § 4 are levers, and a lever
   pulled before anyone is standing on it moves nothing.
