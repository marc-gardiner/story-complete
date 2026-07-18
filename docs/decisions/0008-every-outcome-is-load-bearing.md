# ADR 0008 — Every expected outcome is load-bearing

**Status:** permanent · **Removes:** `expected_outcomes[].severity`, `enum_values.outcome_severity` (schema v1.14) · **Retires:** BR-T1 · **Adds:** `telemetry_binding_required` genre override, `nsm-validate --telemetry-gaps` · **Governs:** BR-T2, BR-T3, BR-T4, BR-CT3

## Decision

An expected outcome has no severity. Every entry in `expected_outcomes[]` is
load-bearing: it must be covered by an assertion, and it must be observable. The
optional `severity: [blocking, warning]` field added in v1.13 is removed, along with
the `outcome_severity` enum and its `enum_enforcement` row.

If an outcome is not worth asserting, it is not an expected outcome — it is prose.
Delete it from the array and leave it in the section body.

## Why

**A severity gradient is an author-controlled opt-out from enforcement.** The whole
architecture rests on the spine not being overridable without being caught
(`CLAUDE.md` § The Enforcement Principle). `severity: warning` is a sanctioned
override, written by the same author whose drift the check exists to catch. It
converts enforcement back into persuasion — the one direction this product is built
to prevent.

**BR-G14 already decided the general case.** *"A warn an author cannot clear is one
they learn to ignore, and that erosion spreads to every warn beside it."* A
per-outcome warning bucket manufactures exactly that erosion, one outcome at a time.

**Rule #2 makes it redundant.** The scene *is* the fixture, so `expected_outcomes[]`
is the assertion list. An entry nobody intends to assert is not a weaker assertion; it
is a claim sitting in the assertion list looking specified. Deleting it is the honest
act, and it is the one the format already supports.

**It was producing a silent under-enforcement, live.** `_pass3_telemetry` filtered on
`outcome.get("severity") != "blocking"`, and only 8 of the corpus's 483 outcomes ever
declared severity. So the observability checks evaluated 8 outcomes total: career-compass reported
`telemetry coverage: 8/8 blocking outcomes instrumented (100%)` — a green 100%
describing 8 of its 59 outcomes — and the other seven universes emitted no telemetry
finding at all, because none had opted in. That is BR-G12's failure (a green run that
checked almost nothing) reached through a different door, and the code also
contradicted the schema, which said absent severity *is* blocking. Two readings of one
field is the field's fault.

## The axis that was actually wanted, and where it lives

Two real distinctions were being conflated into one field:

**Deterministic vs semantic.** Some outcomes cannot be asserted by set membership
("the user feels oriented"). That is a *kind* question, and the layer taxonomy already
answers it: Layer 3 matches by stable ID and blocks, Layer 4 judges semantically and
warns. Severity duplicated that badly and at the wrong altitude.

**How much a team gates on today.** A brownfield adopter cannot cover every outcome on
day one. That is real, and it is **CI policy in the consuming repo**, not a property of
the spec. The pattern is already established: BR-S19 emits a signature-coverage inform
and BR-T4 a telemetry-coverage inform — *the engine reports the number, the consuming
repo's CI sets the bar* (the same split BR-T4 makes for telemetry). The spec states
what must be true; the repo decides what it blocks on this quarter. Weakening the spec
to match a team's current position destroys the record of what was actually promised.

## Consequences — and the two decisions they forced

Removing severity made two things visible that it had been hiding.

**Observability is a product concern, so it is now gated by genre.** With the filter
gone, the telemetry check demanded production instrumentation for 401 outcomes in
Curse of Strahd — a D&D campaign. The `severity == "blocking"` test had been acting as
an accidental opt-in. The real axis is genre, and the mechanism already existed: a new
`telemetry_binding_required` key in `check_override_keys`, defaulting to `suppressed`,
which only `product-spec` turns on. Game campaigns and serialized dramas go to zero.

**BR-T1 is retired: coverage is a number, not a finding per outcome.** Once every
outcome counted, the three product universes produced 165 new warnings — 97 on the
self-model alone, at 0/97 instrumented. None individually clearable without authoring
97 telemetry bindings, which is exactly the erosion BR-G14 names: *a warn an author
cannot clear is one they learn to ignore, and that erosion spreads to every warn beside
it.* BR-S19 already decided this shape for the identical problem — an unsigned node
produces no per-node finding, only a coverage inform, because it is a fact rather than
a defect. An uninstrumented outcome is the same kind of fact.

So BR-T4 reports one number per universe:

```
telemetry coverage: 0/97 outcomes instrumented (0%) — 97 unbound; list them with --telemetry-gaps
```

**The detail stays discoverable, which is the condition this decision was taken under.**
`nsm-validate --telemetry-gaps` lists every unbound outcome grouped by scene, in text or
under a `telemetry_gaps` key in `--format json`, so the gap is actionable without 97
findings burying the two that matter today. The flag honours the genre gate: in a genre
where observability is suppressed it says so rather than listing a check that is not
running.

BR-CT3 ("every blocking outcome maps to an assertion") becomes "every outcome maps to
an assertion". It is still GAP; the rule text is corrected ahead of the check.

## Known limit

Removing the field removes the ability to say "this outcome is aspirational" in the
header. That is deliberate. The vocabulary for an outcome that is not yet real already
exists at node level — `status: draft`, and the scene's own lifecycle — and it applies
to the whole scene, which is the honest granularity. An author who wants half a scene
enforced has a scene that should be two scenes (SPIDR).
