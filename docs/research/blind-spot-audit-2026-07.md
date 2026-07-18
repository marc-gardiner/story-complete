# Blind-Spot Audit — July 2026

**Provenance:** strategic risk analysis conducted 2026-07-16, prompted by the founder's
observation that "nobody seems to be working on anything like this." Grounded in a
same-day landscape check (sources at bottom) and in first-hand authoring-cost data from
the Continuity self-model PR (#134).

**Relation to other research docs:** partially supersedes
`spec-harness-state-of-the-art.md` on one point — the "unclaimed product" claim
(§ 5 of that doc) no longer holds in its broad form. The rest of that document stands.

**Reading instruction:** blind spots are ranked by expected damage if the current
assumption is wrong. Each carries a falsifier — the cheapest observation that would
settle it. A risk without a falsifier is an opinion; none of these are opinions.

---

## 0. The headline finding: the lane is not empty — it stopped being empty while we were building

A mid-2026 arXiv paper describes a "machine-readable spec graph whose nodes carry
explicit contract/design separation, a **Spine** context assembler that scopes agent
context to an ownership path, and a vertical-slice growth protocol" — with
drift-enforced architecture ([Spec Growth Engine, arXiv 2606.27045](https://arxiv.org/html/2606.27045)).
Those are this project's coordinates, including the word *spine*. A second paper
formalizes "governing generated software through invariants and continuous evidence"
([Protocol-Driven Development, arXiv 2605.12981](https://arxiv.org/pdf/2605.12981)) —
which is Continuity-shaped. A third gives the category a working taxonomy —
spec-first / spec-anchored / spec-as-source
([From Code to Contract, arXiv 2602.00180](https://arxiv.org/html/2602.00180v1)) —
in which Story Complete is a spec-anchored tool with conformance enforcement.

**Why the lane feels empty:** vocabulary. Nobody searching for Propp, actants, or
narrative state machines finds competitors, because competitors describe the same
mechanisms in SDD vocabulary: spec graph, drift enforcement, invariants, continuous
evidence. The convergence is real and recent.

**Why the feeling is dangerous:** an empty-lane belief makes framework polishing feel
safe. It is not safe; it is the highest-opportunity-cost activity available.

**Actions:**
- Standing monthly landscape re-survey. In this category a month is a research cycle;
  `spec-harness-state-of-the-art.md` was accurate when written and is already stale.
- Rewrite the differentiation claim from "nobody does conformance testing between spec
  and code" (now false) to the narrower claim that remains true: **nobody derives
  conformance from world-state satisfiability, and nobody has typed contradiction
  semantics.** Reachability ("can this state ever occur?") and `contradicts`-as-merge-block
  remain unduplicated in every source surveyed.

---

## 1. The graveyard is the base rate — the authoring tax is the survival condition

The reason the lane *looked* empty for twenty years is not ignorance. BDD/Cucumber,
MDD, formal methods, and design-by-contract each died the same death: **maintaining the
spec layer cost more than it returned.** Experienced builders priced this and walked.
The 2026 SDD literature's own pragmatic consensus — "spec-anchored, keeping code as the
source of truth and tests as the enforcer" — is the field pre-hedging against the same
tax.

Story Complete is, per node, the most expensive spec format ever proposed to a product
manager: typed preconditions, emotion-vocabulary conformance, actant roles, Proppian
ordinals, pacing windows. First-hand data point from PR #134: speccing **one**
capability correctly took six nodes, two rule edits, a tag-registry entry, glossary
entries, and a golden-fixture update — executed by an LLM with the entire framework in
context. A human author without that context pays more.

The docs know this ("the MDD maintainability trap") but treat the authoring layer as a
roadmap item among others. It is not a feature; it is the survival condition.

**Falsifier:** one external team authors and maintains a universe for 90 days without
the founder in the loop. This is ROADMAP priority 5 (pilot), and it is the only
experiment that matters — every item below it on the priority stack is decoration until
it runs.

---

## 2. Every evidence point is n=1

All eight universes were authored by the founder (with Claude). The self-model is
genuinely the strongest artifact in the corpus — but it is the founder speccing the
founder's tool in the founder's framework: maximum-sympathy conditions. It demonstrates
expressiveness, not adoptability.

Chronium is the only external contact to date, and its principal finding was that the
hooks silently validated nothing (BR-G12). That cuts both ways: the engine's
failure-mode discipline caught and fixed it well, *and* first contact with one real
repository immediately surfaced a survival-threatening silent failure. There is no
evidence yet about author #2 — and author #2 is the product.

**Falsifier:** same as §1 — the pilot. Additionally: any universe PR authored by a
non-founder human that passes the merge gate without founder assistance.

---

## 3. The determinism paradox: the pricing model and the architecture are now in tension

The freemium gate is one rule: *"any server-side token consumption is a paid feature;
deterministic is free."* The Continuity spec work (PR #134) made the enforcement layers
(0–3) deterministic and **blocking**, and made Layer 4 (semantic adequacy) **warn-only**.

Follow the gate logic to its conclusion: the entire enforcement value of Continuity now
belongs to the free tier, and the paid layer is definitionally the one CI can ignore.
Every future strengthening of the determinism story — which the project's bias will
keep producing — weakens the monetization story. This tension will not resolve itself;
it needs a deliberate decision.

**Options:**
- **(a) Gate the artifact, not the computation** *(recommended)* — report history,
  diffs across commits, the hosted API, the CI badge, the report browser. Enforcement
  logic stays free and open; the recurring workflow around it is the subscription.
  Consistent with both the gate principle and the open-core boundary.
- **(b)** Keep Layers 0–3 closed-source despite the open-validator strategy — costs the
  OSS distribution flywheel that the MCP/action channel depends on.
- **(c)** Accept enforcement as free adoption fuel; monetize hosted workflow only —
  honest, but concedes the "conformance is the conversion moment" thesis.

**Falsifier for (a):** a pilot team that runs free local conformance and still converts
for history/API — or declines to, which is equally informative.

---

## 4. The narrative layer is unfalsified as load-bearing

There is no evidence that Proppian ordinals or golden-ratio pacing windows improve
implementations. Split the check inventory honestly:

- **Load-bearing (and now being reinvented by others):** world-state satisfiability,
  typed preconditions/world_change, contradiction semantics, coverage rules.
- **Unproven:** emotional-arc coherence, pacing windows, actant-role completeness —
  plausibly alienating to both personas at once (engineers see poetry, PMs see JSON).

Counterpoint to hold with equal weight: post-convergence (§0), the narrative substrate
is the only non-replicable layer. "Spec graph + drift enforcement" is now everyone's
roadmap; nobody else has narrative theory as the generative grammar of their checks.

**Resolution:** make the unproven checks genre-gated opt-ins (the `check_overrides`
mechanism already exists) and let pilot data decide which of them earn their authoring
cost. Do not remove them pre-emptively; do not require them by default for the
product-spec genre.

**Falsifier:** pilot telemetry — do narrative-layer warnings ever change an authoring
decision? A warning class that is 100% ignored for 90 days is decorative.

---

## 5. The premise has a decay rate

The architecture's founding bet: models revert to training priors forever, so external
deterministic enforcement is permanently necessary. The labs are attacking
spine-override directly — instruction-following improvements, harness-level
verification loops, agentic self-testing. If the override failure rate drops an order
of magnitude, enforcement shrinks from *existential* to *audit trail*.

That would still be a business — compliance evidence is model-independent, and the
academic framing of ["continuous evidence"](https://arxiv.org/pdf/2605.12981) points at
exactly that durable version — but it is a different and smaller business than the
enforcement thesis assumes.

**Watch item, not a falsifier:** track published instruction-adherence /
spec-compliance benchmarks per model generation. The claim "the model cannot be
trusted with the spine" must be re-earned against each frontier release, not asserted
from 2025 evidence.

---

## 6. The distribution clock (restated, because it compounds every other risk)

`spec-harness-state-of-the-art.md` already names it: differentiation without reach
loses to reach without differentiation. §0 makes it worse — the convergence means the
reach players are now converging on the differentiators too. Solo founder, zero
external users, while GitHub/AWS/Cursor ship SDD defaults to their installed bases.

**Action:** the pilot (§1) and the distribution channel (GitHub Action, already built)
are the only two items that compound. Framework work — including the PR that produced
this document — does not compound until there is a second author.

---

## Priority conclusion

Run the pilot. Blind spots 1, 2, and 4 can only be falsified by a second author;
blind spot 3 needs a pricing decision that pilot behaviour will inform; blind spots
0 and 5 are standing watch items with calendar triggers. Nothing currently in the
repository is the binding constraint.

---

## Sources

- [The Spec Growth Engine: Spec-Anchored, Code-Coupled, Drift-Enforced Architecture (arXiv 2606.27045)](https://arxiv.org/html/2606.27045)
- [Protocol-Driven Development: Governing Generated Software Through Invariants and Continuous Evidence (arXiv 2605.12981)](https://arxiv.org/pdf/2605.12981)
- [Spec-Driven Development: From Code to Contract in the Age of AI Coding Assistants (arXiv 2602.00180)](https://arxiv.org/html/2602.00180v1)
- [Spec-Driven Development Is Eating Software Engineering: A Map of 30+ Agentic Coding Frameworks (Medium, 2026)](https://medium.com/@visrow/spec-driven-development-is-eating-software-engineering-a-map-of-30-agentic-coding-frameworks-6ac0b5e2b484)
- [Spec-Driven Development (SDD): The Definitive 2026 Guide (BCMS)](https://thebcms.com/blog/spec-driven-development)
- [What Is Spec-Driven Development? A Complete Guide (Augment Code)](https://www.augmentcode.com/guides/what-is-spec-driven-development)
- [Spec-Driven Development in 2026: Guide + Tool Comparison (CodeMySpec)](https://codemyspec.com/blog/spec-driven-development)
- [Specification-Driven Enforcement in 2026: From Pattern to Pipeline Control (Sesame Disk)](https://sesamedisk.com/specsmaxxing-ai-safety-structured-specifications/)
