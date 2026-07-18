# ADR 0007 — The conformance arms are Continuity, not Marionette

**Status:** permanent · **Renames:** BR-M1…BR-M7 → BR-CT1…BR-CT7 · **Governs:** Priority 7; Goal #9; `object.test-continuity`; `story.continuity-conformance`

## Decision

The three conformance validators are **Continuity**: Test Continuity, Architecture
Continuity, Experience Continuity. Their output is a **continuity report**; a finding is
a **continuity error**. The name "Marionette" is retired everywhere — prose, BR IDs,
node IDs, fixture names, tags.

The rename lands before Priority 7 ships any code, because every artifact that would
make it expensive is still unwritten: BR-M1…BR-M7 are all GAP, no `test.marionette-*`
fixture exists, and the only code references are two prose comments in
`nsm/_canonical.py` and one in `tests/test_ratify.py`. The cost of this rename never
gets lower than it is now.

## Why

**The name pointed at the wrong object.** The Goal #9 thesis says it outright: *"The
implementation is the marionette."* So the metaphor names the artifact under test, but
was attached to the thing testing it. Survivable while Marionette was a Phase 5 paid
feature; not survivable now that Goal #14 resequenced it to the enforcement mechanism —
the load-bearing capability was carrying a name for something else.

**The metaphor claimed control the product does not have and does not want.** Strings
pulling a puppet describes control of generation. Story Complete produces validated
input; AI harnesses generate; the conformance arms check *after* the fact. The product
boundary is the thing that keeps this out of Model-Driven Development's grave
(`docs/research/spec-harness-state-of-the-art.md` § 6) — the name should not spend it.

**Continuity is already the right word in the domain the ontology borrows from.** Film
and television run a continuity function whose entire job is checking that what was shot
matches the script. That is exactly these three arms, at exactly the right altitude:
it names the *check*, not the artifact, and it does not claim authorship over what it
checks. "Continuity error" already means "the artifact contradicts the script" to anyone
who has noticed a coffee cup in a fantasy epic — the term explains itself, which
"Marionette violation" never would.

Rejected: **Conformance** (accurate, zero explanation cost, but generic — it makes the
capability sound like a compliance checkbox rather than the payoff of the architecture)
and **Plumb** (a plumb line reveals deviation without controlling the wall, which fits
the non-overridable spine well, but needs a paragraph before it lands).

## What changes

| Was | Is |
|---|---|
| Marionette | Continuity |
| Test Suite Validator / Architecture Validator / UI Design Validator | Test Continuity / Architecture Continuity / Experience Continuity |
| Marionette report | continuity report |
| Marionette violation | continuity error |
| BR-M1…BR-M7 | BR-CT1…BR-CT7 |
| `test.marionette-*` | `test.continuity-*` |
| `story.marionette-conformance` | `story.continuity-conformance` |
| tag `marionette` | tag `continuity` |

"Marionette layer taxonomy" becomes "the continuity layer taxonomy". The five-layer
sequence, the severity policy, and the BR text itself are unchanged — this ADR renames
and does not redefine.

**BR-CT, not BR-C.** `BR-C` is already Category 8 (Connection Governance) — eight ACTIVE
rules with live fixtures. The obvious prefix was taken, and taking it anyway collided
seven IDs into a category that had them. Worth recording because the collision was not
caught by anything: `nsm/check_rule_coverage.py` parses BR IDs into a `set`, so seven
duplicate IDs silently *deduplicated* and the machine-enforced count fell 85 → 78 with a
green PASS. A BR ID is an identity, and nothing currently enforces that it is unique.

**Experience Continuity, not UI Continuity.** The arm validates what the spec declares
observable (`object.exposes`, `character_state`, `location.spine_function`), which is
wider than a rendered interface and applies to products with no UI at all.

## Known limit

The rename does not survive on its own. `docs/BUSINESS-RULES.md` is the BR catalogue and
`universes/story-complete/` is the self-model; if either keeps a Marionette reference
after this lands, the vocabulary is already drifting and the next author will
reasonably assume both names are live. One name, catalogued once — the same discipline
BR-S17 applies to declared vocabularies (ADR 0005), applied to our own.
