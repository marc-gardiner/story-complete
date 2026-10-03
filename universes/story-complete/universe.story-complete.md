```json
{
  "id": "universe.story-complete",
  "type": "universe",
  "version": "1.2",
  "status": "active",
  "owned_by": "story-complete-team",
  "genre": "product-spec",
  "universe_role": "self-model",
  "tags": ["story-complete", "product-governance"],
  "assertions": [
    {
      "id": "assert.validator-declares-passing-outcome",
      "type": "outcome_exists",
      "subject": "object.nsm-validator",
      "outcome": "validation-passed",
      "description": "The NSM validator must declare a validation-passed outcome. If this assertion fails, the validator object node has drifted from the spec — the outcome was renamed or removed without updating the object node."
    },
    {
      "id": "assert.serializer-declares-export-outcome",
      "type": "outcome_exists",
      "subject": "object.serialized-universe",
      "outcome": "export-produced",
      "description": "The serialized universe object must declare an export-produced outcome. If this assertion fails, the serializer object node has drifted — the outcome was renamed or removed."
    },
    {
      "id": "assert.validation-scenes-reference-determinism-rule",
      "type": "all_reference",
      "subjects": [
        "scene.pass1-passed",
        "scene.pass2-passed",
        "scene.pass3-passed",
        "scene.universe-fixture-passes"
      ],
      "field": "connections.rules_in_effect",
      "target": "rule.determinism-boundary",
      "description": "Every scene that exercises the NSM validator must reference rule.determinism-boundary in its rules_in_effect. The determinism boundary is the physics of the validation pipeline."
    },
    {
      "id": "assert.authoring-scenes-reference-fixture-rule",
      "type": "all_reference",
      "subjects": [
        "scene.schema-consulted",
        "scene.node-authored",
        "scene.node-drafted-with-ai",
        "scene.spec-validated-in-obsidian"
      ],
      "field": "connections.rules_in_effect",
      "target": "rule.scene-as-fixture",
      "description": "Every scene in the authoring surface must reference rule.scene-as-fixture. Authoring scenes must demonstrate awareness that what they are writing is itself a fixture — the scene is the test spec. Covers the manual authoring path (schema-consulted, node-authored), the AI-assisted path (node-drafted-with-ai), and the Obsidian plugin path (spec-validated-in-obsidian)."
    },
    {
      "id": "assert.continuity-declares-conformance-outcome",
      "type": "outcome_exists",
      "subject": "object.test-continuity",
      "outcome": "conformance-report-produced",
      "description": "The Continuity Test Continuity validator must declare a conformance-report-produced outcome. If this assertion fails, the conformance capability has drifted out of the self-model — the outcome was renamed or removed without updating the object node."
    },
    {
      "id": "assert.continuity-scenes-reference-fixture-rule",
      "type": "all_reference",
      "subjects": [
        "scene.test-suite-generated",
        "scene.conformance-gap-detected",
        "scene.conformance-report-produced"
      ],
      "field": "connections.rules_in_effect",
      "target": "rule.scene-as-fixture",
      "description": "Every Continuity conformance scene must reference rule.scene-as-fixture. The entire Test Suite arm rests on the scene being the fixture — stubs, assertions, adversarial cases, and thresholds are reads from scene material, so a conformance scene that does not acknowledge the fixture rule has lost the arm's load-bearing premise."
    },
    {
      "id": "assert.signer-declares-signing-outcome",
      "type": "outcome_exists",
      "subject": "object.ratification-signer",
      "outcome": "node-signed",
      "description": "The ratification signer must declare a node-signed outcome. If this assertion fails, the signing capability has drifted out of the self-model — the outcome was renamed or removed without updating the object node."
    }
  ]
}
```

# Universe: Story Complete

## What This Universe Models

Story Complete modelled with Story Complete. This universe is the canonical reference for the `product-spec` genre — a complete, fully-authored universe specifying the product that contains it. It is simultaneously the tool's self-description and its own test.

The product is the Narrative State Machine (NSM) authoring and validation system. Its three-surface offering: Author (schema-guided node authoring), Validate (deterministic Pass 1-3 integrity checking), and Export (serialization to AI-consumable JSON). The universe models all three surfaces through characters, locations, objects, scenes, stories, and rules.

## Why This Universe Is the Golden Reference

The Three Pigs universe is the golden fixture for the `episodic-comedy` genre — small, complete, and calibrated for structural regression testing. Career Compass is a rich `product-spec` universe but models a fictional product.

This universe models the actual product. When Story Complete's capabilities change — when a new object is added, when a validation rule is updated, when a new pass is introduced — this universe must be updated to reflect the change and must re-pass all validation. The spec and the product are the same thing. Drift between them is immediately visible.

This is the most demanding golden fixture in the corpus. It cannot be a snapshot of the product as it was; it must be current with the product as it is.

## Domain Invariants

The seven assertions in this universe's `assertions[]` block express the load-bearing invariants:

1. **`validator-declares-passing-outcome`** — The NSM validator must have a `validation-passed` outcome. If the validator object is updated without updating its outcomes, this assertion fails.

2. **`serializer-declares-export-outcome`** — The serialized universe must have an `export-produced` outcome. If the serializer object is updated without updating its outcomes, this assertion fails.

3. **`validation-scenes-reference-determinism-rule`** — Every scene that exercises the validator must reference `rule.determinism-boundary`. The determinism boundary is the physics of the validation pipeline.

4. **`authoring-scenes-reference-fixture-rule`** — Every scene in the authoring surface must reference `rule.scene-as-fixture`. The authoring surface is governed by the fixture rule — scenes are the test spec.

5. **`continuity-declares-conformance-outcome`** — The Continuity Test Continuity validator must have a `conformance-report-produced` outcome. If the conformance capability drifts out of the self-model, this assertion fails.

6. **`continuity-scenes-reference-fixture-rule`** — Every Continuity conformance scene must reference `rule.scene-as-fixture`. The Test Suite arm's load-bearing premise is that the scene is the fixture; its scenes must declare it.

7. **`signer-declares-signing-outcome`** — The ratification signer must have a `node-signed` outcome. If the signing capability is changed without updating its outcomes, this assertion fails.

## Scope

**Active (Phase 3 — Author, Validate, Export):**
- `object.node-schema` — authoring schema governance
- `object.universe-graph` — the node file collection
- `object.nsm-validator` — Pass 1-3 + Pass 4 validator
- `object.serialized-universe` — serialize.py output

**Active (Phase 4 — LLM Authoring Layer):**
- `object.llm-authoring-layer` — AI-assisted node authoring (module.llm-authoring) and architecture brief generation (module.architecture-brief)

**Active (Phase 5 — Obsidian Plugin):**
- `object.obsidian-plugin` — community distribution channel; inline validation, graph view, LLM assistant

**Active (Phase 6 — Execution Connectors):**
- `object.execution-connectors` — Jira sync, Gherkin test suite export, GitHub Actions workflow integration

**Active (Continuity — first arm, promoted to the active priority stack):**
- `object.test-continuity` — spec-to-implementation conformance: deterministic Layers 0-3 (extraction, manifest conformance, reference resolution, assertion matching), delegated Layer 4 (semantic adequacy, warn-only), eval_result write-back with outcome-block hashes

**Deprecated 2026-09-24 (Ratification — disabled, not removed):**
- `object.ratification-signer` — `nsm-ratify` still records `ratified: { by, on, sha }`, but the validator no longer verifies it (BR-S19 DISABLED): source control and a reviewed pull request already record who approved what. A universe carrying any `ratified` block gets one inform saying they are not checked. Re-enabling is a decision; its one known precondition, BUG-A14, was fixed 2026-10-03

All objects are fully specified. Phase 4-6 and Continuity capabilities are authored and in the graph; their delivery is phased but their contracts are complete.

## Regression Contract

Any change to the Story Complete product that adds a new capability, changes an existing outcome, or modifies a validation rule must be reflected in this universe and must re-pass all four validation passes before the change can merge. The universe is the spec. The product cannot diverge from its own spec.
