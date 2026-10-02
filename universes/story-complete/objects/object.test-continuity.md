```json
{
  "id": "object.test-continuity",
  "type": "object",
  "version": "1.3",
  "status": "active",
  "owned_by": "story-complete-team",
  "outcomes": {
    "test-stubs-emitted": "one test stub exists per active scene in the spec graph — setup chain derived from typed preconditions, assertions from Expected Outcomes (by stable outcome ID), adversarial cases from When It Goes Wrong, NFR checks from rules_in_effect, pass threshold carried from the scene header",
    "coverage-map-computed": "a deterministic map exists from every active scene and every expected outcome to the test entries that cover them — traceability is set arithmetic over stable IDs, not a semantic judgment",
    "out-of-genre-refused": "a universe whose genre declares no implementation to check is refused by name, stating the genre — the arm does not run and does not return an empty result that reads as clean",
    "manifest-provenance-required": "a test manifest carrying no extraction provenance is rejected unread — no later layer runs against a self-report, and the extractor that collected the tests is the tool that signs for them",
    "violation-reported": "a conformance violation is reported as a machine-readable object: rule id, scene id, outcome id, expected versus actual — the deterministic layers (0-3) block; only Layer 4 semantic findings warn",
    "next-instruction-emitted": "every deterministic violation carries a precise, templated next instruction naming the exact node, outcome, and gap to close — the closed-loop regeneration contract; the instruction text is never LLM-generated",
    "conformance-report-produced": "a structured conformance report exists stating, per scene and per expected outcome, whether the implementation's test suite covers and passes what the spec declares",
    "conformance-format-explained": "the report's structure is documented: layers run, findings per layer with severity, coverage ratios, and the eval_result records produced — the same validated inputs always produce the same report",
    "eval-result-written": "immutable eval_result nodes are written back into the universe, each recording scene id, run date, pass rate, declared threshold, result, and a content hash of the scene's outcome block at run time — every per-outcome verdict is one a layer observed, joined through the tests that assert that outcome, and an outcome no layer judged is recorded as such rather than inheriting the scene's verdict",
    "stale-eval-detected": "a scene whose latest eval_result hash no longer matches its current outcome block is reported as conformance unknown — an edited spec deterministically invalidates its own conformance claim",
    "eval-result-immutable": "an eval_result that was edited after it was written is a blocking Pass 1 failure — the record carries its own content hash, so immutability is caught rather than merely asked for",
    "manifest-join-unambiguous": "a manifest reporting the same test_id twice in results[] is refused, exactly as a duplicate in tests[] is — the join takes the last entry for a repeated key, so a retry harness emitting fail-then-pass would have the run record a pass over a suite that failed",
    "extracted-results-join": "every result the runner reports carries the id the runner collected for that test, so a result for a declared test always joins — including a test inside a class; a runner result that matches no collected test halts extraction rather than being dropped, because a manifest must not claim a suite ran while discarding what it observed",
    "unjudged-suite-answers-coverage-only": "a manifest carrying no judged results — the key absent, or present and empty — reports that it answered coverage and not pass/fail, so a run in which no scene could be judged never presents as a clean one",
    "partial-run-never-reads-as-pass": "a run whose results judge some scenes and not others never reports a clean pass over the rest — a scene with any outcome no result judged is named as conformance unknown, a scene none of whose covering tests has a result blocks because its threshold was never shown to be met, and the report stops claiming it answered pass/fail while anything is unknown"
  },
  "exposes": [
    "test-stubs-emitted",
    "coverage-map-computed",
    "out-of-genre-refused",
    "manifest-provenance-required",
    "violation-reported",
    "next-instruction-emitted",
    "conformance-report-produced",
    "conformance-format-explained",
    "eval-result-written",
    "stale-eval-detected",
    "eval-result-immutable",
    "manifest-join-unambiguous",
    "extracted-results-join",
    "unjudged-suite-answers-coverage-only",
    "partial-run-never-reads-as-pass"
  ],
  "depends_on": ["object.serialized-universe"],
  "tags": ["story-complete", "product-governance", "continuity"],
  "connections": {
    "scenes": [
      "scene.test-suite-generated",
      "scene.conformance-gap-detected",
      "scene.conformance-report-produced"
    ],
    "rules": ["rule.determinism-boundary", "rule.scene-as-fixture"]
  }
}
```

# Object: The Test Continuity (Continuity, first arm)

## What This Does

The Test Continuity validator is the first arm of Continuity — the conformance triad that checks generated implementation artifacts against the spec graph. AI harnesses generate; Continuity checks. The spec is the script the implementation is checked against.

Its output in generation mode is a **language-neutral test plan**, not runnable test code. The plan names, per scene, the setup chain, the assertions with their stable outcome IDs, the adversarial cases, the NFR checks, and the pass bar; rendering it into a runner is the harness's work, not this validator's. That boundary is the product's own — Story Complete produces validated input, harnesses generate artifacts — and it is also practical: Layer 0 extraction is runner-native and client-side, so the consumer's stack is not knowable here.

This arm answers one question deterministically: **does the implementation's test suite cover and pass what the spec declares?** It reads the serialized universe (`object.serialized-universe`) — never raw markdown — and runs the five-layer sequence defined in `docs/ARCHITECTURE.md` § The continuity layer taxonomy:

- **Layer 0 — Extraction.** The test manifest is derived from the implementation artifact by deterministic extraction (test collection), never accepted as an unverified self-description. A manifest without extraction provenance is rejected **unread** — no later layer runs, because matching assertions against a self-report produces a confident answer to the wrong question. Observed behaviour over described behaviour. The format is `docs/CONTINUITY-MANIFEST.md`; the provenance block names the extractor that collected the tests, which is what makes the claim auditable. It is deliberately weak — a determined harness can fabricate it — and catches the failure that happens by default rather than by malice: a harness summarising its own work instead of collecting it. The reference extractor holds itself to the same rule for results. It used to rebuild each result's test id from the runner's dotted class name, which turned a test inside a class into a path that does not exist, and then quietly filtered out every result that failed to join — so every class-based test's result vanished from every manifest, while the checker's own guard against unjoinable results never saw one. Each result now carries the id the runner collected for that test. The only results left out are those for tests the extractor omitted because it could not tell their scene; a result that matches nothing the runner collected stops extraction.
- **Layer 1 — Manifest conformance.** The extracted manifest parses and conforms to its format spec. Two of those format rules exist because breaking them is silent rather than loud. `results[]` joins to `tests[]` on `test_id`, and the join takes the last entry for a repeated key — so a duplicate does not make the join ambiguous, it makes it **wrong**, and a retry harness emitting `t1: fail` then `t1: pass` would have the run record a pass over a suite that failed. `tests[]` already refused duplicates for that reason; `results[]` now does too. And a manifest whose `results[]` is present but **empty** answers coverage only: the flag was a key-presence test, so an empty array claimed the run had answered pass/fail while no scene could be judged, and the run presented as clean. An unrun suite reported as passing is BR-G12's failure through another door.
- **Layer 2 — Reference resolution.** Every manifest entry maps to an existing node ID; every active scene has at least one covering test.
- **Layer 3 — Assertion matching.** Every expected outcome maps to at least one assertion by stable outcome ID; adversarial cases and `rules_in_effect` NFR checks are covered; the scene's `pass_threshold` is respected. Set arithmetic, not judgment. There is no severity to exempt an outcome from this — every entry in `expected_outcomes[]` is load-bearing (ADR 0008). A run that judged only part of the suite is held to the same honesty as one that judged none of it. A manifest whose results cover some scenes is not collection-only, so it used to claim it had answered pass/fail and report `pass` while a scene whose covering tests had no result was simply skipped — a pass over an outcome nothing judged, whose real verdict may have been a failure. Now a scene with any unjudged outcome is listed as conformance unknown, a scene none of whose covering tests has a result blocks under the threshold rule, and `answered` drops pass/fail whenever anything is unknown.
- **Layer 4 — Semantic adequacy.** Does the covering test meaningfully exercise the outcome? Delegated to the calling agent's LLM. Findings warn; they never block.

The determinism boundary sits between Layer 3 and Layer 4, mirroring the validator's own Pass 1-3 / Pass 4 split. Deterministic findings block. An LLM judgment never gates a merge.

## What It Applies To

Continuity checks a spec against a running implementation, so it applies to the **`product-spec` genre only**. A game campaign and a serialized drama have no implementation to check; asking them for a covering test per scene is a category error, and the answer would be a report full of findings no author could ever clear.

The gate is the genre profile — `meta.genre-profiles.yaml` § `check_override_keys` → `continuity_applies` — because genre is where this project already records what kind of thing a universe is, and a second opt-in field would be a second answer to the same question. A universe outside the genre is **refused by name, stating the genre**. It is not quietly skipped and it does not return an empty plan: an empty result is indistinguishable from a clean one, and reading absence as approval is the failure BR-G12 exists to name.

## The Fixture Is Already Written

The scene is the fixture (`rule.scene-as-fixture`). Stub generation is therefore a read, not an authoring act: the `## Setup` section is the fixture setup, typed preconditions define the setup chain, `## Expected Outcomes` is the assertion list, `## When It Goes Wrong` is the adversarial case set, `rules_in_effect` names the NFR checks, and `pass_threshold` is the pass bar. The validator emits one test stub per active scene from material the spec author already wrote.

## Closed-Loop Regeneration

A violation is not a red X. Every Layer 0-3 finding is a machine-readable object — rule id, scene id, outcome id, expected versus actual — rendered through a deterministic template into the precise next instruction for the generating harness. The literature on spec-driven tooling is unambiguous: models comply with precise, falsifiable invariants, not with "follow the spec." The template preserves that precision; the instruction text is never LLM-generated.

## The Write-Back Contract

**The writer records; it does not judge.** Every per-outcome verdict comes from Layer 3, where the tests and their outcomes both are: an outcome is `pass` when every test asserting it passed, `fail` when one did not, `skip` when no test asserts it, and `unknown` when a test asserts it but the suite reported no outcome for that test. The writer derived them instead — from one scene-level boolean, true when a BR-CT8 finding existed for the scene. BR-CT8 is computed over covering *tests* and carries no outcome ID, so a scene that missed its threshold recorded **every** outcome as failing, including outcomes whose covering tests passed, and one that met it recorded every outcome as passing even when covering tests failed. `pass_rate` was consequently always exactly 0.0 or 1.0 and never the observed rate. An immutable evidence record that overstates is the one thing this subsystem exists to prevent, so the rate is now taken over the outcomes a layer actually judged, and a scene where nothing was judged is `inconclusive` rather than a pass at 0/0.

Runs conclude by writing immutable `eval_result` nodes into the universe: scene id, run date, pass rate, declared threshold, result, and a content hash of the scene's outcome block at run time. The **outcome block** is exactly `expected_outcomes` + `world_change` + `pass_threshold` — the header fields a conformance claim depends on, and no prose. The prose section is the human mirror of the outcome array; hashing it too would report stale on a reworded bullet, and a staleness signal that fires on cosmetic edits is one authors learn to ignore. That scope is fixed permanently from the first `eval_result` written (ADR 0006). The hash is what closes the loop deterministically — a scene edited after its last eval is *conformance unknown*, not passing, and the stale-eval check reports it without any process discipline required. An `eval_result` node is never edited after creation; a new run writes a new node — and that is now **enforced, not asked for**: each record carries `sealed: { on, sha }`, its own content hash at write time, and a record whose hash no longer matches blocks at Pass 1 (BR-S21). The hash reuses the ratification primitive with `sealed` excluded from it, for the same reason `ratified` is excluded: a hash cannot include itself.

## What It Does Not Do

It does not judge whether a test is well-written — that is Layer 4, and Layer 4 warns. It does not read the implementation's source code; it reads the extracted test manifest and the test runner's output, preserving the boundary that Story Complete never sees the consumer's code. It does not generate the implementation; it validates what the harness generated.

## What It Depends On

`object.serialized-universe` — the serialized graph is the spec-side input to every Continuity run. The spec is consumed in its validated, machine-readable form, so a universe that fails validation can never be a conformance baseline.
