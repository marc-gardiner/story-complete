```json
{
  "id": "scene.conformance-gap-detected",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "story-complete-team",
  "primary_character": "character.engineering-lead",
  "location": "location.conformance-check",
  "object": "object.test-suite-validator",
  "scene_type": "standard",
  "coverage_role": "adversarial",
  "pass_threshold": 0.95,
  "prominence": "major",
  "preconditions": [
    "the generated test suite and coverage map exist (scene.test-suite-generated outcome: test-stubs-emitted)"
  ],
  "character_state": {
    "emotional": "skeptical",
    "expectation": "The harness reported the implementation complete — but self-reports are exactly what {{character.name}} has learned not to trust",
    "fear": "The conformance check will pass on a flattering description of the implementation rather than on the implementation itself"
  },
  "character_state_after": {
    "emotional": "confident",
    "shift": "The gap was real, it was invisible in the harness's own summary, and the report named it precisely — the spine caught the override instead of {{character.name}} catching it in staging"
  },
  "world_change": [
    {
      "id": "violation-reported",
      "description": "The conformance report contains a blocking finding as a machine-readable object: the layer that caught it, the scene ID, the blocking outcome ID with no covering assertion, and expected versus actual — a fact about set membership, not an opinion",
      "outcome_type": "state-change"
    },
    {
      "id": "next-instruction-emitted",
      "description": "The violation carries its templated next instruction: the exact node, outcome ID, and gap to close, rendered deterministically from the violation object — the precise, falsifiable form that generating harnesses actually comply with",
      "outcome_type": "explanation"
    }
  ],
  "tags": [
    "story-complete",
    "product-governance",
    "marionette"
  ],
  "expected_outcomes": [
    {
      "id": "scene.conformance-gap-detected/o1",
      "outcome": "**The uncovered blocking outcome is reported, and the report blocks** — a deterministic-layer finding gates the run; it is never downgraded to advice."
    },
    {
      "id": "scene.conformance-gap-detected/o2",
      "outcome": "**The finding is machine-readable and names the exact scene ID and outcome ID** — never a prose summary that the receiving harness must interpret."
    },
    {
      "id": "scene.conformance-gap-detected/o3",
      "outcome": "**The next instruction is rendered from the violation object by template** — deterministic, reproducible, and free of LLM-generated text."
    },
    {
      "id": "scene.conformance-gap-detected/o4",
      "outcome": "**Detection is reproducible** — the same manifest and the same serialized universe produce the same finding on every run."
    }
  ],
  "connections": {
    "follows_from": [
      "scene.test-suite-generated"
    ],
    "leads_to": [
      "scene.conformance-report-produced"
    ],
    "contrasts_with": [
      "scene.conformance-report-produced"
    ],
    "rules_in_effect": [
      "rule.determinism-boundary",
      "rule.scene-as-fixture"
    ]
  }
}
```

# Scene: Conformance Gap Detected

## Setup

The generated suite exists (`scene.test-suite-generated` outcome `test-stubs-emitted`). The AI harness has iterated on the implementation and reports it complete. {{character.name}} does not take the harness's word for it — the whole point of this place is that nobody has to. They trigger a conformance run.

The run's Layer 0 extracts the test manifest from the implementation artifact itself: actual test collection, not the harness's summary of what it built. A manifest without extraction provenance would be rejected here — a self-report that conforms to the spec proves nothing about the code.

## The Interaction

Layers run in order. Layer 1 passes: the extracted manifest parses. Layer 2 passes: every manifest entry maps to a real node ID, every active scene has at least one covering test. Layer 3 fails: one scene's blocking expected outcome — present in the coverage map, carrying its stable outcome ID — appears in no assertion in the extracted manifest. The harness generated a test for the scene but quietly dropped the outcome its training priors found implausible. This is the spine-override failure mode, caught as a set-membership fact.

The report blocks. The finding is a machine-readable object: layer, scene ID, outcome ID, expected versus actual. Rendered through the deterministic template, it becomes the next instruction — naming the exact assertion to add and the outcome ID it must carry. No LLM wrote any of this text. Layer 4 never ran; a run that fails a deterministic layer has nothing for the semantic layer to adjudicate.

{{character.name}} hands the instruction back to the harness. This is closed-loop regeneration: violation in, precise correction out.

## Expected Outcomes

- **The uncovered blocking outcome is reported, and the report blocks** — a deterministic-layer finding gates the run; it is never downgraded to advice. `severity: blocking`
- **The finding is machine-readable and names the exact scene ID and outcome ID** — never a prose summary that the receiving harness must interpret. `severity: blocking`
- **The next instruction is rendered from the violation object by template** — deterministic, reproducible, and free of LLM-generated text. `severity: blocking`
- **Detection is reproducible** — the same manifest and the same serialized universe produce the same finding on every run. `severity: blocking`

## When It Goes Wrong

**The manifest is a self-report.** A harness submits its own description of the test suite instead of an extraction-derived manifest. Layer 0 rejects it outright — validating a self-report would reintroduce, at the proof layer, the exact persuasion problem the graph exists to eliminate.

**The violation is real but the finding is semantic.** A test covers the outcome ID but exercises it emptily (asserts true, mocks everything). Layer 3 passes — the set arithmetic is satisfied — and only Layer 4 can see the emptiness. Layer 4 warns; it does not block. The warning names the suspect test, and the decision to act on an LLM judgment belongs to {{character.name}}, never to the merge gate.

## World Change

After this scene, `violation-reported` and `next-instruction-emitted` hold. The gap is on record, the correction is in flight, and nothing about the exchange depended on trusting the harness.

## Connections

This scene follows from `scene.test-suite-generated` and leads to `scene.conformance-report-produced`. It contrasts with that scene — same character, same location, same object, opposite outcome: this is the run that blocks, that is the run that proves.
