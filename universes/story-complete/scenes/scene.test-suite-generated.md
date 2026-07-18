```json
{
  "id": "scene.test-suite-generated",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "story-complete-team",
  "primary_character": "character.engineering-lead",
  "location": "location.conformance-check",
  "object": "object.test-continuity",
  "scene_type": "threshold",
  "coverage_role": "happy-path",
  "pass_threshold": 0.9,
  "prominence": "moderate",
  "preconditions": [
    "the serialized universe exists and is current (scene.universe-serialized outcome: export-produced)"
  ],
  "character_state": {
    "emotional": "curious",
    "expectation": "The spec graph already contains everything a test suite needs — the stubs should be a read, not an authoring act",
    "fear": "The generated stubs will be generic scaffolding that ignores the scene material, forcing the team to hand-write the traceability anyway"
  },
  "character_state_after": {
    "emotional": "confident",
    "shift": "Every stub names the scene it covers and the outcome IDs it asserts; the suite's shape was determined by the graph, not by a template — the spec is doing the work the PRD never could"
  },
  "world_change": [
    {
      "id": "test-stubs-emitted",
      "description": "One test stub exists per active scene: setup chain from typed preconditions, one assertion per Expected Outcomes entry carrying its stable outcome ID, adversarial cases from When It Goes Wrong, NFR checks from rules_in_effect, and the scene's declared pass_threshold",
      "outcome_type": "state-change"
    },
    {
      "id": "coverage-map-computed",
      "description": "A deterministic map exists from every active scene and every expected outcome to the test entries that cover them — computed by set arithmetic over stable IDs, reproducible on every run",
      "outcome_type": "verification"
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
      "id": "scene.test-suite-generated/o1",
      "outcome": "**Every active scene in the serialized universe has exactly one emitted stub** — no scene is silently skipped; stubs are deduplicated."
    },
    {
      "id": "scene.test-suite-generated/o2",
      "outcome": "**Every assertion in every stub carries the stable outcome ID of the Expected Outcomes entry it covers** — traceability is established at generation time, not reconstructed later."
    },
    {
      "id": "scene.test-suite-generated/o3",
      "outcome": "**Generation is deterministic** — the same serialized universe produces the same stubs and the same coverage map on every run."
    },
    {
      "id": "scene.test-suite-generated/o4",
      "outcome": "**Adversarial cases and NFR checks appear in the stub whenever the scene declares them** — When It Goes Wrong entries and rules_in_effect are carried through, not dropped."
    }
  ],
  "connections": {
    "follows_from": [
      "scene.universe-serialized"
    ],
    "leads_to": [
      "scene.conformance-gap-detected"
    ],
    "rules_in_effect": [
      "rule.determinism-boundary",
      "rule.scene-as-fixture"
    ]
  }
}
```

# Scene: Test Suite Generated

## Setup

The universe has been validated and serialized (`scene.universe-serialized` outcome `export-produced`). {{character.name}}'s team has an implementation generated from that spec by an AI harness. What does not yet exist is the connective tissue: a test suite whose shape is determined by the spec graph rather than by the harness's own idea of what matters.

{{character.name}} runs the Test Continuity validator in generation mode against the serialized universe. No LLM is invoked. The tool reads the graph.

## The Interaction

The validator walks every active scene in the serialized universe. For each one it emits a test stub assembled entirely from material the spec author already wrote — because the scene *is* the fixture:

- The **setup chain** is derived from the scene's typed preconditions, resolved transitively through the `world_change` outcomes of upstream scenes.
- Each **assertion** corresponds to one `## Expected Outcomes` entry and carries that outcome's stable ID, so coverage is later checkable by set membership rather than by semantic comparison.
- Each **adversarial case** comes from `## When It Goes Wrong`.
- Each **NFR check** comes from the rules named in `rules_in_effect`.
- The **pass bar** is the scene's declared `pass_threshold`.

Alongside the stubs, the validator computes the coverage map: scene ID → covering tests, outcome ID → covering assertions. Every outcome is in it; there is no severity that would keep one out (ADR 0008). The map is the Layer 2/3 input for every subsequent conformance run.

## Expected Outcomes

- **Every active scene in the serialized universe has exactly one emitted stub** — no scene is silently skipped; stubs are deduplicated.
- **Every assertion in every stub carries the stable outcome ID of the Expected Outcomes entry it covers** — traceability is established at generation time, not reconstructed later.
- **Generation is deterministic** — the same serialized universe produces the same stubs and the same coverage map on every run.
- **Adversarial cases and NFR checks appear in the stub whenever the scene declares them** — When It Goes Wrong entries and rules_in_effect are carried through, not dropped.

## When It Goes Wrong

**The universe was serialized from an unvalidated state.** A universe that fails validation can never be a conformance baseline — stubs generated from an incoherent graph assert incoherent things. The validator refuses to generate from a serialization that does not carry a passing validation record.

**The universe is not a product spec.** Continuity checks a spec against a running implementation, and a game campaign or a serialized drama has none — every scene would be reported uncovered by a test suite that was never supposed to exist. The validator refuses the run and names the genre it refused, so the answer is *this arm does not apply to you* rather than an empty plan indistinguishable from a clean one.

**Outcomes lack stable IDs.** A spec authored before the structured outcome format has prose-only Expected Outcomes. The validator emits the stubs but marks their assertions untraceable — Layer 3 cannot run on them, and the report says so rather than silently degrading to a weaker check.

## World Change

After this scene, `test-stubs-emitted` and `coverage-map-computed` hold. The suite exists with its traceability built in, and the conformance loop has its baseline.

## Connections

This scene follows from `scene.universe-serialized` — the serialized graph is Continuity's spec-side input. It leads to `scene.conformance-gap-detected`, where the generated suite meets the implementation's actual behaviour.
