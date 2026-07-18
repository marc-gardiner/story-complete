# Continuity Slice 3 — Implementation Plan

**Date:** 2026-07-18
**Scope:** Layers 0–3 of the Test Continuity arm — extraction, manifest conformance,
reference resolution, assertion matching — plus the eval-writer and the closed-loop
violation contract.
**Spec:** `object.test-continuity`, `scene.conformance-gap-detected`,
`scene.conformance-report-produced`; layer taxonomy in `docs/ARCHITECTURE.md`.
**Promotes:** BR-CT1…BR-CT7 from GAP to ACTIVE.
**Depends on:** slice 2 (`tools/continuity_plan.py`), ADR 0006 (the fingerprint),
ADR 0008 (every outcome is load-bearing).

---

## 0. Three things to fix before any of it

### 0.1 Continuity is product-spec only, and slice 2 does not know that

Continuity checks a spec against a running implementation. A game campaign and a
serialized drama have no implementation, so the arm does not apply to them — the same
reasoning ADR 0008 applied to telemetry, one level up.

Slice 2 shipped without that constraint, and it shows: **the golden fixture is
`three-pigs`, which is `serialized-drama`.** The canonical Continuity fixture is
currently a universe Continuity would refuse to run against.

| Universe | Genre | Scenes | Continuity applies |
|---|---|---|---|
| career-compass | product-spec | 18 | yes |
| plausible | product-spec | 4 | yes |
| story-complete | product-spec | 23 | yes |
| three-pigs, curriculum-unit | serialized-drama | 5, 8 | no |
| curse-of-strahd | game-campaign | 76 | no |
| requirements-conflict | contract | 6 | no |
| issue-triage | maintenance-service | 6 | no |

**Work:**
- `continuity_plan.generate()` refuses a non-product-spec universe, naming the genre —
  the same shape as its existing refusal for a universe that does not validate.
- Golden fixture moves to **`plausible`**: product-spec, 4 scenes, 17 outcomes.
  `tests/golden/continuity-plan-plausible.json`.
- Retire `tests/golden/continuity-plan-three-pigs.json`; keep one test asserting
  three-pigs is *refused*, which is the more valuable assertion.
- ROADMAP names `test.test-continuity-three-pigs`; rename to `test.continuity-plausible`.

**Decided: the gate is the genre.** It is the mechanism already in use
(`check_override_keys`) and costs nothing. A universe-level opt-in field would let a
`contract` universe opt in later, but there is no such consumer, and a field added
speculatively is a field to support forever.

**Target and golden fixture are different jobs, and story-complete is only one of them.**
`docs/ARCHITECTURE.md` already names story-complete the first and highest-priority
Continuity target, *because its spec exists and is maintained*. That stands. But a
byte-pinned golden needs to be stable, and CLAUDE.md **mandates** that story-complete
changes on every capability PR. A plan golden pins the full outcome text of every scene,
so every capability PR would regenerate it — and a golden regenerated reflexively has
stopped catching anything. So:

| Universe | Role | Asserted by |
|---|---|---|
| `plausible` | golden fixture | byte-for-byte diff; small, external, stable |
| `story-complete` | the real target | **invariants, not bytes** — every active scene covered, every outcome traceable, no unresolved templates, generation deterministic |

The invariant tests mean the self-model cannot silently break, while editing one of its
scenes does not churn a fixture. Same split `test.golden-story-complete` already makes
for validator output, applied to a more volatile artifact.

### 0.2 The BR-CT6 fingerprint hashes the wrong thing, and it freezes on first write

`nsm/_canonical.py::outcome_canonicalize` covers `world_change`, `pass_threshold`, and
the **`## Expected Outcomes` prose section**. The machine-readable outcomes now live in
the `expected_outcomes[]` header array — which is what Layer 3 actually matches against.
The schema v1.13 changelog flagged this as a slice-3 dependency, and it is now sharper
than when it was written: ADR 0008 stripped 294 prose `severity:` markers, so every
prose-derived hash has already moved once.

Per ADR 0006, this scope becomes permanent the moment the first `eval_result` embeds a
hash. **It must be re-pointed before the eval-writer runs, and never after.**

**Work:** re-point `outcome_canonicalize` at `expected_outcomes[]` + `world_change` +
`pass_threshold`. Prose leaves the hash — it is the human mirror, not the contract.
Update ADR 0006's "one fingerprint, two consumers" note. Fixture:
`test.continuity-stale-eval`.

### 0.3 There is no graph object — and the self-model says there is

> **CANCELLED — see [ADR 0009](../decisions/0009-the-universe-graph-is-the-directory.md).**
> All three claims below were checked against the code and do not hold. The partitions
> already exist (`_pass3.py` builds them once into `_Ctx`); adjacency construction is
> confined to `_pass3_graph.py` in three places that share no traversal; and
> `object.universe-graph` describes the author's *directory of markdown files*, not an
> in-memory object — so the drift was between the glossary note and the node, and the
> note was the wrong one. The refactor adds lines rather than removing them, which is
> this section's own abandonment criterion. Retained below as the record of what was
> proposed and why it was not built.

**What exists.** One thin file-level type: `NodeFile`, a dataclass of
`path, node_id, node_type, header: dict, prose`. Plus `Issue`. That is the whole object
layer.

**What does not.** A model of what the files collectively describe. A scene, a story, a
character and a rule are all the same class, told apart by a `node_type` *string*. There
is no `Scene` carrying `preconditions` and `world_change` — every access is dict
spelunking: `.header.get("status")` in 17 places, `.header.get("world_change")` in 7,
`follows_from` handled in 43.

**And there is no graph at all.** `_build_edges` lives in `serialize.py` and exists only
to produce the export. Every Pass 3 check rebuilds its own adjacency inline —
`_p3_check_circular_follows_from` opens with its own dict comprehension over
`follows_from`. We are not traversing a graph; we are re-deriving one per check.

**This is live self-model drift.** `canonical-glossary.yaml` declares
`object.universe-graph` as *"the in-memory representation of a universe as a directed
graph of typed edges."* That object does not exist in code. By this repo's own rule the
self-model must be current and drift is a documentation failure — so this is a declared
capability with no implementation, and it predates this plan.

**Why it becomes load-bearing now.** Slice 3 is almost entirely graph work: resolving
coverage maps, walking transitive setup chains, matching sets across scenes. Doing that
with a 44th ad-hoc `follows_from` traversal is where the cost stops being theoretical.

**What to build — and what not to.**

Build a thin **read model**: a `UniverseGraph` constructed once, owning the nodes, the
typed edges, and the indices every pass currently rebuilds.

```
UniverseGraph(nodes)
  .scenes / .stories / .objects / .rules      # the partitions passes open with
  .node(id)                                    # resolution, once
  .edges_of_type("follows_from")               # typed edge access
  .downstream(id) / .upstream(id)              # traversal, computed once
  .active                                      # the draft/stub partition, once
```

**Do not build typed classes per node type.** A `Scene` dataclass mirroring the schema
would be a *second statement of the schema*, and second statements drift — precisely the
failure BR-G11 and BR-G13 exist to catch. The header dict stays the source of truth, so
`meta.schema.yaml` remains authoritative and a new optional field needs no code change.
The graph owns *structure* (which nodes, which edges, which partitions); the header owns
*content*.

**This is a refactor, so it must prove it changed nothing.** `nsm/test/baseline.py`
exists for exactly this: capture every universe's full validator output before, diff
after, require byte-identical across all eight. A behavioural difference here means the
refactor was not one.

**Work:**
- `nsm/_graph.py` — the read model, built from `dict[str, NodeFile]`.
- Pass 3 checks migrate to querying it instead of rebuilding adjacency. Migrate the
  `follows_from` traversals first; they are the duplicated ones.
- `serialize._build_edges` becomes a consumer rather than the only implementation.
- Self-model: `object.universe-graph` gains outcomes describing what it actually does —
  the drift closes in the same PR that makes the claim true.
- Verification: `baseline.py` byte-identical on all eight universes; 100/100 fixtures.

**Scope discipline:** this is a deletion exercise, not a new layer. If the diff adds
lines to Pass 3 rather than removing them, the abstraction is wrong and should be
abandoned rather than argued for.

---

## 1. The manifest format (BR-CT1, Layer 0)

Nothing downstream can be built until the manifest exists. It is the implementation-side
counterpart to the test plan slice 2 emits.

```json
{
  "manifest_version": "1.0",
  "provenance": {
    "extractor": "story-complete-pytest@0.1.0",
    "method": "runner-collection",
    "collected_at": "2026-07-18T00:00:00Z",
    "commit": "abc123",
    "command": "pytest --collect-only -q"
  },
  "tests": [
    { "test_id": "tests/test_dashboard.py::test_first_data",
      "scene": "scene.first-data-arrives",
      "asserts": ["scene.first-data-arrives/o1", "scene.first-data-arrives/o2"],
      "kind": "happy-path",
      "nfr_checks": ["rule.no-personal-data"] }
  ],
  "results": [
    { "test_id": "tests/test_dashboard.py::test_first_data",
      "outcome": "pass", "duration_ms": 12 }
  ]
}
```

**The provenance block is the whole of BR-CT1.** A manifest without it is rejected
unread. It is deliberately weak — a determined harness can fabricate it, exactly as
ADR 0006 says of the ratification hash — but it catches the real and recurring failure:
a harness summarising its own work instead of collecting it.

**Decision needed:** do we ship reference extractors, or only specify the format?

- **Specify only.** Cheapest. But "extracted, not self-reported" becomes unenforceable
  in practice — every consumer hand-rolls the step the rule exists to guarantee.
- **Ship one reference extractor** (pytest first; Chronium is JS, so vitest second).
  ~150 lines each, runs client-side, and makes the provenance claim mean something
  because the extractor stamps it.

**Recommendation: ship pytest first**, specify the format so others can follow. The rule
is worth little without at least one honest producer.

---

## 2. The layers (BR-CT2…BR-CT5, BR-CT7)

`tools/continuity_check.py` — plan in, manifest in, report out. Pure and deterministic;
no filesystem, no clock, no LLM. Same shape as `build_plan`.

| Layer | Rule | Severity | Check |
|---|---|---|---|
| 0 | BR-CT1 | block | `provenance` present and well-formed |
| 1 | — | block | manifest parses and conforms to the format |
| 2 | BR-CT2 | block | every `test.scene` resolves to a node; every active scene has ≥1 covering test |
| 3 | BR-CT3 | block | every outcome ID in the plan appears in some `asserts[]` |
| 3 | BR-CT4 | warn | every adversarial case has a covering negative test |
| 3 | BR-CT5 | warn | every `rules_in_effect` rule has a covering NFR check |
| 3 | BR-CT6 | warn | latest `eval_result` hash matches the scene's current outcome block |
| 4 | BR-CT7 | block (meta) | the generator refuses to emit a Layer 4 finding at blocking severity |

**Layers short-circuit.** A Layer 2 failure stops the run — matching assertions against
a manifest whose references do not resolve produces noise, not findings. This mirrors
"if Pass 2 fails, Pass 3 is skipped".

**BR-CT3 now governs all 483 corpus outcomes**, not the 8 that once opted in (ADR 0008).
There is no default to invent and no severity policy to decide inside the matcher.

**BR-CT4 and BR-CT5 are `warn` by catalogue.** Note the tension with ADR 0008: a warn
nobody can clear is the erosion BR-G14 names. Adversarial coverage is clearable — the
harness writes the negative test — so warn is defensible here in a way the telemetry
warning was not. Worth re-checking against real corpus numbers once it runs.

---

## 3. The violation contract and closed-loop regeneration

Every Layer 0–3 finding is an object, never a sentence:

```json
{ "rule": "BR-CT3", "layer": 3, "severity": "block",
  "scene": "scene.first-data-arrives",
  "outcome_id": "scene.first-data-arrives/o2",
  "expected": "an assertion carrying scene.first-data-arrives/o2",
  "actual": "no assertion in the extracted manifest carries this outcome ID" }
```

Rendered to the next instruction by a **deterministic template**. The instruction text
is never LLM-generated — that is `scene.conformance-gap-detected/o3`, and it is the
mechanism the whole closed loop rests on. `--format agent` emits the rendered
instruction; `--format json` emits the objects.

---

## 4. The eval-writer (write-back)

`tools/eval_writer.py` — takes runner results, writes one immutable `eval_result` node
per evaluated scene via `nsm/_node_write.py` (already extracted for this purpose).

Fields exist in the schema except one: **the outcome-block hash has no home**. Schema
v1.16 adds `outcome_block_sha` to `eval_result.required_header_fields`, and
(v1.15 was taken by step 2's fingerprint re-point — documenting a permanent hash
contract is a schema semantics change and the checklist requires the bump), and
`outcome_detail[]` keys on `outcome_id` (already corrected in v1.14's example).

**Immutability needs enforcing, not just asserting.** `scene.conformance-report-produced`
says Pass 1 checks an eval_result has no edit history. Nothing does today. Candidate
BR-S21: an `eval_result` whose content hash differs from a recorded self-hash is a
blocking Pass 1 failure — reusing `content_hash`, not inventing a third scheme.

---

## 5. Layer 4 (semantic adequacy)

Warn-only, and **must be a registered reasoning module** (`meta.reasoning-modules.yaml`)
— Rule #1, non-negotiable. `module.test-adequacy`: input is the covering test plus the
outcome text, output is adequate/thin plus a reason.

BR-CT7 is the guard: the report generator refuses to emit a Layer 4 finding at blocking
severity. Fixture `test.continuity-semantic-severity` asserts the generator raises rather
than downgrades — a silent downgrade would be the same class of defect as the severity
filter ADR 0008 removed.

**Recommendation: defer Layer 4 to slice 4.** Layers 0–3 are the enforcement claim;
Layer 4 is advisory by construction and needs an API key, an eval baseline, and a
`prompt_version`. Shipping 0–3 first gets Chronium a usable gate sooner.

---

## 6. Sequence

Each step follows the docs-first ordering: BUSINESS-RULES → self-model → schema →
fixture → code.

| # | Work | Promotes | Notes |
|---|---|---|---|
| 1 | ~~Genre gate + golden moved to plausible; story-complete invariants~~ **SHIPPED** (PR #146) | — | § 0.1; small, unblocks honest fixtures |
| 2 | ~~Re-point the BR-CT6 fingerprint~~ **SHIPPED** (schema v1.15) | — | § 0.2; **must precede step 7** — scope now frozen |
| 3 | ~~`UniverseGraph` read model~~ **CANCELLED** ([ADR 0009](../decisions/0009-the-universe-graph-is-the-directory.md)) | — | § 0.3; the premise did not survive contact with the code |
| 4 | Manifest format spec + pytest extractor | BR-CT1 | § 1; the format is the contract |
| 5 | `continuity_check.py` Layers 1–2 | BR-CT2 | short-circuits before matching |
| 6 | Layer 3 matching | BR-CT3, CT4, CT5 | set arithmetic over stable IDs |
| 7 | eval-writer + schema v1.15 + staleness | BR-CT6 | freezes the fingerprint |
| 8 | Violation contract + `--format agent` | — | closed loop |
| 9 | Layer 4 + BR-CT7 | BR-CT7 | **slice 4** — deferred |
| 10 | BR-S21 — eval_result immutability enforced | BR-S21 | § 4; closes existing self-model drift |

Steps 1–2 are the prerequisites that survived; step 3 is cancelled (ADR 0009). Steps 4–6 are the enforcement core. Step 7 is the one with a permanent
consequence.

---

## 7. Fixtures

`test.continuity-unextracted-manifest`, `test.continuity-uncovered-scene`,
`test.continuity-unasserted-outcome`, `test.continuity-uncovered-adversarial`,
`test.continuity-uncovered-nfr`, `test.continuity-stale-eval`,
`test.continuity-semantic-severity`, plus `test.continuity-plausible` (golden).

These are **pytest fixtures, not `nsm/test/` universe fixtures** — the checker is a tool
taking two inputs, not a validator pass over a universe, the same call slice 2 made. The
Category 11 preamble in BUSINESS-RULES currently says `nsm/test/test.continuity-*`; it
needs correcting, and BR-G17 now protects the ID namespace while that happens.

---

## 8. Decisions taken (2026-07-18)

1. **Genre gate**, not a universe-level opt-in field (§ 0.1).
2. **Ship a pytest reference extractor** alongside the format spec (§ 1) — BR-CT1's
   "extracted, not self-reported" is unenforceable without at least one honest producer.
3. **Layer 4 deferred to slice 4** (§ 5). Layers 0–3 are the enforcement claim; Layer 4
   is advisory by construction and needs an API key, an eval baseline and a
   `prompt_version`. Shipping 0–3 first gets Chronium a usable gate sooner.
4. **BR-S21 added** for `eval_result` immutability (§ 4) — the self-model already claims
   Pass 1 enforces it, so today's state is drift.
5. **`plausible` is the golden fixture; `story-complete` is the target**, asserted by
   invariants rather than bytes (§ 0.1).
6. **`UniverseGraph` read model added as a prerequisite** (§ 0.3) — the last cheap
   moment, same argument as the fingerprint.

## 9. Still open

- **Manifest `kind` vocabulary** (§ 1) — `happy-path` / `adversarial` / `nfr` mirrors
  `coverage_role`, but BR-CT4 needs to know which tests are negative tests. Either reuse
  `coverage_role`'s enum (and register it in `enum_values`, per ADR 0005) or define a
  manifest-side vocabulary. Decide when writing the format spec, not before.
- **BR-CT4/CT5 severity** (§ 2) — catalogued `warn`. Defensible, because adversarial
  coverage is clearable by writing the test, unlike a telemetry binding. Worth
  re-checking against real corpus numbers once it runs rather than assuming.
