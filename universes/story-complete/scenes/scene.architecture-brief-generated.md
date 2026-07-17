```json
{
  "id": "scene.architecture-brief-generated",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "story-complete-team",
  "primary_character": "character.engineering-lead",
  "secondary_characters": [
    "character.spec-author"
  ],
  "location": "location.review-session",
  "object": "object.llm-authoring-layer",
  "scene_type": [
    "resolution",
    "happy-path"
  ],
  "pass_threshold": 0.85,
  "prominence": "major",
  "preconditions": [
    {
      "source": "scene.narrative-reviewed",
      "outcome": "narrative-accepted"
    }
  ],
  "character_state": {
    "emotional": "optimistic",
    "expectation": "The generated brief will name specific bounded context candidates by object ID and trace the primary event flow from the world_change chains \u2014 not generic service boundary language",
    "fear": "The brief will be generic architecture language that could have been written without reading the spec at all \u2014 bounded contexts named by convention, not by what the universe actually declares"
  },
  "character_state_after": {
    "emotional": "peaceful",
    "shift": "The brief is grounded \u2014 every boundary claim cites a specific object node, every event flow traces a specific world_change chain, every NFR contract quotes a specific rule assertion; the architecture emerges from the spec, not from convention"
  },
  "world_change": [
    {
      "id": "brief-generated",
      "description": "An architecture brief exists: bounded context candidates derived from object nodes, event flows sketched from follows_from chains and world_change outcomes, NFR contract list from rule node assertions, dependency graph from depends_on fields",
      "outcome_type": "state-change"
    },
    {
      "id": "architecture-grounded",
      "description": "The engineering lead has confirmed that each architectural claim in the brief cites a specific node ID \u2014 the brief is a derivative of the spec, not a parallel document",
      "outcome_type": "verification"
    }
  ],
  "tags": [
    "story-complete",
    "product-governance",
    "phase-4"
  ],
  "expected_outcomes": [
    {
      "id": "scene.architecture-brief-generated/o1",
      "outcome": "**Every bounded context candidate in the brief cites a specific object node ID** \u2014 claims like \"the validation service\" are insufficient; the claim must cite `object.nsm-validator`."
    },
    {
      "id": "scene.architecture-brief-generated/o2",
      "outcome": "**Every event flow step cites a specific world_change outcome ID** \u2014 the flow is traceable to the spec's world_change declarations, not inferred from prose."
    },
    {
      "id": "scene.architecture-brief-generated/o3",
      "outcome": "**Every NFR contract quotes the rule node's assertion field verbatim** \u2014 the engineering lead can cross-reference the brief against the rule file to confirm accuracy."
    },
    {
      "id": "scene.architecture-brief-generated/o4",
      "outcome": "**The dependency graph reflects the objects' depends_on declarations** \u2014 no dependencies are invented; all declared dependencies are included."
    },
    {
      "id": "scene.architecture-brief-generated/o5",
      "outcome": "**The brief does not claim capabilities for stub objects** \u2014 `object.obsidian-plugin` and `object.execution-connectors` are noted as Phase 5-6 planned boundaries, not current capabilities."
    }
  ],
  "connections": {
    "follows_from": [
      "scene.narrative-reviewed"
    ],
    "contrasts_with": [],
    "rules_in_effect": [
      "rule.determinism-boundary",
      "rule.scene-as-fixture"
    ]
  }
}
```

# Scene: Architecture Brief Generated

## Setup

The manual review is complete (`scene.narrative-reviewed` outcome `narrative-accepted`). The engineering lead has confirmed that the spec is sufficient to begin architectural design — the object nodes name the bounded context candidates, the world_change chains describe the event flows, and the rule nodes are the NFR contracts.

Now the Phase 4 capability runs. `module.architecture-brief` receives the serialized universe JSON and generates a structured architecture brief. {{character.name}} (the engineering lead) and the spec-author are both present in the review session. The spec-author has run `serialize.py` immediately before this scene to ensure the export is current.

## The Interaction

`module.architecture-brief` receives the serialized universe as input. It identifies every object node and reads its prose to extract bounded context candidates. For each object, it asks: does this object have a coherent, single-responsibility scope that could constitute a service or module boundary? It reads `depends_on` to build the dependency graph between objects.

The module traces the universe's `follows_from` chains and `world_change` outcomes to sketch the primary event flows. The events are named by the `world_change[].id` values — specific outcome IDs, not generic event names. The event flow sketch shows which outcomes produced by which scenes are consumed as preconditions by which downstream scenes.

Rule nodes are read as NFR contracts. Each rule's `assertion` field becomes a line in the NFR section of the brief. Rules with `escalation_threshold` are flagged as requiring ongoing monitoring rather than one-time validation.

The generated brief is structured:
1. **Bounded context candidates** — each object with its prose-derived scope summary and key outcomes
2. **Primary event flows** — follows_from chain summaries with world_change outcome IDs
3. **NFR contracts** — rule assertions formatted as measurable statements
4. **Dependency graph** — depends_on relationships between objects, surfacing build/deploy order constraints

{{character.name}} reads the brief. She evaluates each claim against what she knows the spec says. A claim without a specific node ID is a signal that the module has drifted to generic language — she asks for the source node. Every bounded context claim should map to a specific `object.*` ID. Every event flow step should cite a specific `world_change[].id`.

## Expected Outcomes

- **Every bounded context candidate in the brief cites a specific object node ID** — claims like "the validation service" are insufficient; the claim must cite `object.nsm-validator`. `severity: blocking`
- **Every event flow step cites a specific world_change outcome ID** — the flow is traceable to the spec's world_change declarations, not inferred from prose. `severity: blocking`
- **Every NFR contract quotes the rule node's assertion field verbatim** — the engineering lead can cross-reference the brief against the rule file to confirm accuracy. `severity: blocking`
- **The dependency graph reflects the objects' depends_on declarations** — no dependencies are invented; all declared dependencies are included. `severity: blocking`
- **The brief does not claim capabilities for stub objects** — `object.obsidian-plugin` and `object.execution-connectors` are noted as Phase 5-6 planned boundaries, not current capabilities. `severity: warning`

## When It Goes Wrong

**The module produces generic bounded context names.** The brief describes a "data persistence layer" and an "API gateway" without citing any object node IDs. {{character.name}} recognises this as training-knowledge output — the model fell back on generic microservices patterns rather than reading the universe. The spec-author re-runs the module with an explicit instruction: "Name each bounded context by its object node ID. Do not use generic service names."

**The module invents an event that does not appear in any world_change.** The brief describes a "UserProfileUpdated" event that does not appear as a `world_change[].id` anywhere in the universe. {{character.name}} cannot trace it to the spec. This is a hallucination — the module has invented plausible architecture from training knowledge. The spec-author searches the serialized JSON for the event name, confirms it is absent, and removes the invented step from the brief.

**The brief claims a rule is an automated check.** `rule.graph-flatness` is a design constraint enforced by review, not a validator check. The brief claims it is automatically enforced in the CI pipeline. {{character.name}} flags this — the rule's review_frequency is `on-architecture-change` and its assertion describes a design principle. The brief is corrected.

**The serialized export is stale.** The spec was updated after the last serialization run. The brief reflects the prior spec state. {{character.name}} notices a discrepancy between the brief's object list and what she reviewed in `scene.narrative-reviewed`. The spec-author re-runs the serializer and re-runs the module.

## World Change

After this scene, an architecture brief exists that is grounded in the universe spec — every claim is traceable to a specific node. `brief-generated` is produced. The engineering lead has verified the grounding: `architecture-grounded` is produced. The spec is not only valid and human-reviewable — it is also machine-derivable into architectural artefacts.

## Connections

This scene follows from `scene.narrative-reviewed` and is the resolution of `story.stakeholder-handoff`. It contrasts with `scene.contradiction-flagged` — the contradiction scene is the adversarial counterpart where the spec's incoherence surfaces rather than resolving into a useful artefact.
