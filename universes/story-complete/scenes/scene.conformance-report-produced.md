```json
{
  "id": "scene.conformance-report-produced",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "story-complete-team",
  "primary_character": "character.engineering-lead",
  "location": "location.conformance-check",
  "object": "object.test-continuity",
  "scene_type": "resolution",
  "coverage_role": "happy-path",
  "pass_threshold": 0.9,
  "prominence": "major",
  "preconditions": [
    "the generated test suite and coverage map exist (scene.test-suite-generated outcome: test-stubs-emitted)",
    "the prior violation was corrected via its templated instruction (scene.conformance-gap-detected outcome: next-instruction-emitted)"
  ],
  "character_state": {
    "emotional": "hopeful",
    "expectation": "The corrected suite should clear every deterministic layer — the instruction named exactly one gap and the harness closed exactly that gap",
    "fear": "A green report that {{character.name}} cannot fully trust — proof that goes stale silently the moment the spec moves again"
  },
  "character_state_after": {
    "emotional": "satisfied",
    "shift": "The report is proof, not reassurance — and because every eval_result carries the outcome-block hash it was proved against, the proof knows its own expiry condition; the next spec edit flips it to conformance unknown by arithmetic, not by anyone remembering"
  },
  "world_change": [
    {
      "id": "conformance-report-produced",
      "description": "A structured conformance report exists stating, per scene and per expected outcome, that the implementation's extracted test suite covers and passes what the spec declares — deterministic layers clean, semantic layer findings listed as warnings",
      "outcome_type": "signal"
    },
    {
      "id": "conformance-format-explained",
      "description": "The report's structure is documented: layers run, findings per layer with severity, coverage ratios, and the eval_result records produced — the same validated inputs always produce the same report",
      "outcome_type": "explanation"
    },
    {
      "id": "eval-result-written",
      "description": "Immutable eval_result nodes exist in the universe, one per scene evaluated, each recording scene id, run date, pass rate, declared threshold, result, and the content hash of the scene's outcome block at run time",
      "outcome_type": "state-change"
    }
  ],
  "tags": [
    "story-complete",
    "product-governance",
    "continuity",
    "happy-path"
  ],
  "expected_outcomes": [
    {
      "id": "scene.conformance-report-produced/o1",
      "outcome": "**The report states conformance per scene and per blocking outcome** — a structured verdict, not an aggregate green light that hides which claims were actually checked."
    },
    {
      "id": "scene.conformance-report-produced/o2",
      "outcome": "**One immutable eval_result node exists per evaluated scene, carrying the outcome-block hash and declared threshold at run time** — the write-back is part of the run, not an optional follow-up."
    },
    {
      "id": "scene.conformance-report-produced/o3",
      "outcome": "**Layer 4 findings appear as warnings and only warnings** — the report generator itself respects the determinism boundary; an LLM judgment never appears at blocking severity."
    },
    {
      "id": "scene.conformance-report-produced/o4",
      "outcome": "**The report is reproducible** — the same serialized universe, manifest, and runner output produce the same report on every run."
    },
    {
      "id": "scene.conformance-report-produced/o5",
      "outcome": "**The report distinguishes passed from unknown** — any scene whose latest eval_result hash mismatches its current outcome block is reported as conformance unknown, never as passing."
    }
  ],
  "connections": {
    "follows_from": [
      "scene.conformance-gap-detected"
    ],
    "leads_to": [],
    "rules_in_effect": [
      "rule.determinism-boundary",
      "rule.scene-as-fixture"
    ]
  }
}
```

# Scene: Conformance Report Produced

## Setup

The harness applied the templated instruction from `scene.conformance-gap-detected` — the missing assertion now exists and carries the outcome ID it was told to carry. {{character.name}} triggers the re-run. Same serialized universe, same extraction, same layers in the same order.

## The Interaction

Layer 0 re-extracts the manifest from the corrected implementation. Layers 1 and 2 pass as before. Layer 3 now passes: every blocking outcome ID in the coverage map appears in at least one assertion, every adversarial case has its negative test, every `rules_in_effect` rule has its NFR check, and the test runner's output clears each scene's declared `pass_threshold`. Layer 4 runs last — the delegation prompt goes to {{character.name}}'s own agent, which reviews whether the covering tests meaningfully exercise their outcomes. It returns one warning about a thin assertion. The warning is listed. It blocks nothing.

The report is produced: per scene, per expected outcome — covered, passed. Then the write-back: one immutable `eval_result` node per scene, each carrying the content hash of the scene's outcome block at run time. The hash is the report's honesty mechanism. When any scene's `expected_outcomes`, `world_change`, or `pass_threshold` change, the recorded hash stops matching and that scene's conformance state becomes *unknown* — deterministically, with no process discipline required. Proof, in this system, knows when it has expired.

{{character.name}} attaches the report to the release. This is the moment the architecture was built for: the spec was authored once, but this check recurs on every meaningful commit — conformance is the recurring artifact, authoring is the one-time one.

## Expected Outcomes

- **The report states conformance per scene and per blocking outcome** — a structured verdict, not an aggregate green light that hides which claims were actually checked.
- **One immutable eval_result node exists per evaluated scene, carrying the outcome-block hash and declared threshold at run time** — the write-back is part of the run, not an optional follow-up.
- **Layer 4 findings appear as warnings and only warnings** — the report generator itself respects the determinism boundary; an LLM judgment never appears at blocking severity.
- **The report is reproducible** — the same serialized universe, manifest, and runner output produce the same report on every run.
- **The report distinguishes passed from unknown** — any scene whose latest eval_result hash mismatches its current outcome block is reported as conformance unknown, never as passing.

## When It Goes Wrong

**The spec moves after the report.** A scene's Expected Outcomes are edited the day after a green report. Nothing needs to notice: the recorded hash no longer matches, and the next report — or any staleness query — shows that scene as conformance unknown. The failure mode this kills is the one {{character.name}} has lived with for years: a proof document that everyone still believes and no one has re-run.

**Someone edits an eval_result to make history look better.** The node is immutable by rule — Pass 1 checks it has no edit history after creation. A new run writes a new node; the old record stands. An audit trail that can be retouched is not an audit trail.

**The suite ran, but some results never arrived.** One scene's covering tests reported; another's were lost between the runner and the manifest. The run is not collection-only — it carries results — so the old report claimed it had answered pass/fail and said `pass`, over a scene nothing judged whose real verdict was a failure. Now the scene with no results blocks, any scene with an unjudged outcome is named as conformance unknown, and the report stops claiming pass/fail authority it does not have. A partial run is not a green one.

## World Change

After this scene, `conformance-report-produced`, `conformance-format-explained`, and `eval-result-written` hold. The universe now contains its own conformance history, hash-anchored to the spec state each run proved against.

## Connections

This scene follows from `scene.conformance-gap-detected` and is the story's resolution — no outgoing edges. Its contrast with that scene is declared from the adversarial side: same character, location, and object; there the run blocks, here it proves.
