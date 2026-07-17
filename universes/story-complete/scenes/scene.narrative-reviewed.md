```json
{
  "id": "scene.narrative-reviewed",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "story-complete-team",
  "primary_character": "character.engineering-lead",
  "secondary_characters": [
    "character.spec-author"
  ],
  "location": "location.review-session",
  "object": "object.serialized-universe",
  "scene_type": [
    "standard",
    "happy-path"
  ],
  "pass_threshold": 0.85,
  "prominence": "major",
  "preconditions": [
    {
      "source": "scene.summary-extracted",
      "outcome": "summary-ready"
    }
  ],
  "character_state": {
    "emotional": "skeptical",
    "expectation": "The narrative summary will describe what the product does without describing how it will be built \u2014 useful for stakeholders, insufficient for architecture",
    "fear": "The spec will be legible as a story but will not answer the architecture questions: what are the bounded contexts, what are the event flows, what are the NFR contracts"
  },
  "character_state_after": {
    "emotional": "peaceful",
    "shift": "The spec is architecturally grounded \u2014 the object nodes name the bounded context candidates, the world_change chains describe the event flows, and the rule nodes are the NFR contracts; the review session has produced a clear basis for architecture"
  },
  "world_change": [
    {
      "id": "narrative-accepted",
      "description": "The engineering lead has reviewed the narrative summary and confirmed that the spec is sufficient to begin architectural design: bounded context candidates are identified, event flows are legible, and NFR contracts are measurable",
      "outcome_type": "verification"
    },
    {
      "id": "architecture-basis-confirmed",
      "description": "The engineering lead can name the bounded context candidates, trace the primary event flow, and state every rule assertion as a measurable NFR contract \u2014 the spec has crossed the handoff threshold",
      "outcome_type": "signal"
    }
  ],
  "tags": [
    "story-complete",
    "product-governance",
    "happy-path"
  ],
  "expected_outcomes": [
    {
      "id": "scene.narrative-reviewed/o1",
      "outcome": "**{{character.name}} can name the bounded context candidates from the object nodes** \u2014 without prompting from the spec-author."
    },
    {
      "id": "scene.narrative-reviewed/o2",
      "outcome": "**{{character.name}} can trace at least one complete event flow from the world_change chain** \u2014 the validation pipeline event flow is the primary example."
    },
    {
      "id": "scene.narrative-reviewed/o3",
      "outcome": "**{{character.name}} can state every rule assertion as a measurable NFR contract** \u2014 not as prose aspiration but as the exact assertion field value."
    },
    {
      "id": "scene.narrative-reviewed/o4",
      "outcome": "**The review produces no open questions that should have been in the spec** \u2014 questions about design decisions are expected; questions about what the spec means are spec failures."
    },
    {
      "id": "scene.narrative-reviewed/o5",
      "outcome": "**{{character.name}} distinguishes active and stub capabilities without the spec-author having to explain the stub concept** \u2014 the status field is self-explanatory in context."
    }
  ],
  "connections": {
    "follows_from": [
      "scene.summary-extracted"
    ],
    "contrasts_with": [],
    "rules_in_effect": [
      "rule.scene-as-fixture",
      "rule.narrative-integrity-framework"
    ],
    "leads_to": [
      "scene.architecture-brief-generated"
    ]
  }
}
```

# Scene: Narrative Reviewed

## Setup

{{character.name}} (the engineering lead) has received the narrative summary assembled from the serialized universe (`scene.summary-extracted` outcome `summary-ready`). The spec-author is present in the review session to answer questions.

{{character.name}} arrives with specific architectural questions she wants the spec to answer. She has reviewed enough PRDs to know that a narrative that reads well may still be architecturally ambiguous — bounded contexts unstated, event flows implicit, NFR contracts expressed as prose aspirations rather than measurable assertions.

Her benchmark for a spec that is ready to drive architecture: she should be able to name the bounded context candidates, sketch the primary event flows, and state the NFR contracts as assertions — without asking the spec-author to clarify anything that should have been in the spec.

## The Interaction

{{character.name}} reads the story journey summaries. She reads the scene expected outcomes. She reads the rule assertions.

She evaluates the object nodes as bounded context candidates. `object.nsm-validator` is the validation bounded context. `object.universe-graph` is the authoring state context. `object.serialized-universe` is the export context. The boundaries are named in the spec. She does not have to infer them from the prose.

She traces the event flow. The `follows_from` chain from `scene.schema-consulted` through `scene.universe-fixture-passes` is the event flow of the validation pipeline. The world_change outcomes at each step (`authoring-schema-reviewed`, `node-authored`, `schema-conformant`, `references-resolved`, `semantic-graph-valid`, `universe-assertions-satisfied`) are the domain events. She can read them from the spec without additional explanation.

She reads the rule assertions:
- `rule.determinism-boundary.assertion` — no LLM calls in the deterministic pipeline. Measurable.
- `rule.scene-as-fixture.assertion` — scene is the fixture. Architectural constraint on the testing strategy.
- `rule.contradiction-must-resolve.assertion` — contradicts connection blocks merge. Merge gate specification.

She has enough. She can begin architecture.

One question emerges: the stub objects (`object.llm-authoring-layer`, `object.obsidian-plugin`, `object.execution-connectors`) are planned but unspecified. She wants to understand the boundaries between the current system and the planned extensions. The spec-author explains that stub nodes are intentionally thin — the boundary is the stub's ID, not its capability. The extension points are named but not specified until Phase 4-6.

{{character.name}} accepts this. The current spec is complete for Phase 3. The extensions are marked.

## Expected Outcomes

- **{{character.name}} can name the bounded context candidates from the object nodes** — without prompting from the spec-author. `severity: blocking`
- **{{character.name}} can trace at least one complete event flow from the world_change chain** — the validation pipeline event flow is the primary example. `severity: blocking`
- **{{character.name}} can state every rule assertion as a measurable NFR contract** — not as prose aspiration but as the exact assertion field value. `severity: blocking`
- **The review produces no open questions that should have been in the spec** — questions about design decisions are expected; questions about what the spec means are spec failures. `severity: warning`
- **{{character.name}} distinguishes active and stub capabilities without the spec-author having to explain the stub concept** — the status field is self-explanatory in context. `severity: warning`

## When It Goes Wrong

**The spec passes validation but does not answer the architecture questions.** The object nodes are named but their `## What This Does` prose is too vague to identify bounded context boundaries. {{character.name}} has specific questions about `object.universe-graph` — what is its state model? where are its consistency boundaries? — that the spec does not answer. She sends the spec-author back to `location.authoring-environment` with a list of questions. The spec is valid; it is not complete.

**The rule assertions are present but not measurable.** `rule.graph-flatness.assertion` describes a design principle, not a measurable threshold. {{character.name}} cannot express this as a CI check. The spec-author notes this is correct — `rule.graph-flatness` is a design constraint, not an automated check. {{character.name}} accepts the distinction.

**The stub nodes create ambiguity about scope.** {{character.name}} is not sure whether `object.llm-authoring-layer` is in scope for her current architectural design. The spec-author clarifies: stub nodes are out of scope for the current phase. The architecture she designs today does not need to accommodate them yet. The boundary is the stub's existence, not its capability.

## World Change

After this scene, the engineering lead has reviewed the narrative summary and confirmed the spec is sufficient for architectural design. `narrative-accepted` is produced. The story complete product narrative has returned — from the authoring environment, through validation, through serialization, to architectural input.

## Connections

This scene follows from `scene.summary-extracted`. It foreshadows `scene.architecture-brief-generated` — Phase 4 will automate what was done manually here.
