# Story Complete — Self-Model Graph (from front-matter only)

`universes/story-complete/` is the self-model: Story Complete specifies its own implementation using the same NSM schema it applies to every other universe. The graphs below are generated from that universe's JSON front-matter blocks — no prose read.

This means the graph you are looking at is Story Complete's spec of itself, rendered by the same tool (`tools/mermaid_graph.py`) that can render any universe.

> Run it yourself:
> ```bash
> python tools/mermaid_graph.py --universe story-complete --wrap-md
> python tools/mermaid_graph.py --universe story-complete --types scene,story \
>     --connections follows_from,leads_to,contrasts_with,foreshadows --wrap-md
> ```

---

## Node inventory (from front-matter `type` fields)

| Type | Count | IDs |
|---|---|---|
| `story` | 8 | spec-authoring, validation-driven-iteration, ai-assisted-authoring, plugin-assisted-authoring, export-and-consume, delivery-export, stakeholder-handoff, contradiction-resolution |
| `scene` | 17 | schema-consulted, node-authored, node-drafted-with-ai, pass1-passed, pass2-passed, pass3-passed, universe-fixture-passes, universe-serialized, ai-context-injected, authoring-context-exported, gherkin-exported, summary-extracted, narrative-reviewed, architecture-brief-generated, spec-validated-in-obsidian, contradiction-flagged, contradiction-resolved |
| `object` | 8 | node-schema, universe-graph, nsm-validator, serialized-universe, llm-authoring-layer, authoring-context, obsidian-plugin, execution-connectors |
| `character` | 2 | spec-author, engineering-lead |
| `location` | 4 | authoring-environment, validation-pipeline, serialized-output, review-session |
| `rule` | 4 | determinism-boundary, scene-as-fixture, contradiction-must-resolve, graph-flatness |

---

## Full Graph — All Node Types and Connection Types

```mermaid
graph TD

    classDef story     fill:#2563eb,color:#fff,stroke:#1d4ed8
    classDef scene     fill:#16a34a,color:#fff,stroke:#15803d
    classDef adversarial fill:#dc2626,color:#fff,stroke:#b91c1c
    classDef character fill:#7c3aed,color:#fff,stroke:#6d28d9
    classDef location  fill:#d97706,color:#fff,stroke:#b45309
    classDef object    fill:#0891b2,color:#fff,stroke:#0e7490
    classDef rule      fill:#be123c,color:#fff,stroke:#9f1239
    classDef condition fill:#64748b,color:#fff,stroke:#475569
    classDef arc       fill:#166534,color:#fff,stroke:#14532d

    %% ── STORY ──
    story_ai_assisted_authoring(["story.ai-assisted-authoring
(core-journey)"])
    story_contradiction_resolution(["story.contradiction-resolution
(recovery, adversarial)"])
    story_delivery_export(["story.delivery-export
(core-journey)"])
    story_export_and_consume(["story.export-and-consume
(core-journey)"])
    story_plugin_assisted_authoring(["story.plugin-assisted-authoring
(core-journey)"])
    story_spec_authoring(["story.spec-authoring
(onboarding)"])
    story_stakeholder_handoff(["story.stakeholder-handoff
(core-journey)"])
    story_validation_driven_iteration(["story.validation-driven-iteration
(core-journey)"])

    %% ── SCENE ──
    scene_ai_context_injected["scene.ai-context-injected
(resolution, happy-path)"]
    scene_architecture_brief_generated["scene.architecture-brief-generated
(resolution, happy-path)"]
    scene_authoring_context_exported["scene.authoring-context-exported
(threshold)"]
    scene_contradiction_flagged["scene.contradiction-flagged
(standard, adversarial)"]
    scene_contradiction_resolved["scene.contradiction-resolved
(resolution, happy-path)"]
    scene_gherkin_exported["scene.gherkin-exported
(threshold, happy-path)"]
    scene_narrative_reviewed["scene.narrative-reviewed
(standard, happy-path)"]
    scene_node_authored["scene.node-authored
(standard)"]
    scene_node_drafted_with_ai["scene.node-drafted-with-ai
(threshold, happy-path)"]
    scene_pass1_passed["scene.pass1-passed
(resolution, happy-path)"]
    scene_pass2_passed["scene.pass2-passed
(threshold)"]
    scene_pass3_passed["scene.pass3-passed
(standard)"]
    scene_schema_consulted["scene.schema-consulted
(threshold)"]
    scene_spec_validated_in_obsidian["scene.spec-validated-in-obsidian
(threshold, happy-path)"]
    scene_summary_extracted["scene.summary-extracted
(threshold)"]
    scene_universe_fixture_passes["scene.universe-fixture-passes
(resolution, happy-path)"]
    scene_universe_serialized["scene.universe-serialized
(threshold)"]

    %% ── CHARACTER ──
    character_engineering_lead("character.engineering-lead")
    character_spec_author("character.spec-author")

    %% ── LOCATION ──
    location_authoring_environment>"location.authoring-environment"]
    location_review_session>"location.review-session"]
    location_serialized_output>"location.serialized-output"]
    location_validation_pipeline>"location.validation-pipeline"]

    %% ── OBJECT ──
    object_authoring_context["object.authoring-context"]
    object_execution_connectors["object.execution-connectors"]
    object_llm_authoring_layer["object.llm-authoring-layer"]
    object_node_schema["object.node-schema"]
    object_nsm_validator["object.nsm-validator"]
    object_obsidian_plugin["object.obsidian-plugin"]
    object_serialized_universe["object.serialized-universe"]
    object_universe_graph["object.universe-graph"]

    %% ── RULE ──
    rule_contradiction_must_resolve{"rule.contradiction-must-resolve"}
    rule_determinism_boundary{"rule.determinism-boundary"}
    rule_graph_flatness{"rule.graph-flatness"}
    rule_scene_as_fixture{"rule.scene-as-fixture"}

    %% ── EDGES (from front-matter connections only) ──

    story_stakeholder_handoff -->|appears in| character_engineering_lead
    story_spec_authoring -->|appears in| character_spec_author
    story_validation_driven_iteration -->|appears in| character_spec_author
    story_contradiction_resolution -->|appears in| character_spec_author
    story_export_and_consume -->|appears in| character_spec_author
    location_authoring_environment -->|leads to| location_validation_pipeline
    location_authoring_environment -.-|present at| object_node_schema
    location_authoring_environment -.-|present at| object_universe_graph
    location_serialized_output -->|leads to| location_review_session
    location_review_session -.-|present at| object_serialized_universe
    location_review_session ==>|governs| rule_scene_as_fixture
    location_validation_pipeline -->|leads to| location_serialized_output
    location_serialized_output -.-|present at| object_serialized_universe
    location_validation_pipeline -.-|present at| object_nsm_validator
    location_validation_pipeline ==>|governs| rule_determinism_boundary
    object_authoring_context -->|exercises| scene_authoring_context_exported
    object_authoring_context -->|depends on| object_nsm_validator
    object_execution_connectors -->|exercises| scene_gherkin_exported
    object_execution_connectors -->|depends on| object_serialized_universe
    object_llm_authoring_layer -->|exercises| scene_node_drafted_with_ai
    object_llm_authoring_layer -->|exercises| scene_architecture_brief_generated
    object_llm_authoring_layer ==>|governs| rule_determinism_boundary
    object_llm_authoring_layer -->|depends on| object_node_schema
    object_node_schema -->|exercises| scene_schema_consulted
    object_node_schema -->|exercises| scene_node_authored
    object_node_schema ==>|governs| rule_determinism_boundary
    object_nsm_validator -->|exercises| scene_pass1_passed
    object_nsm_validator -->|exercises| scene_pass2_passed
    object_nsm_validator -->|exercises| scene_pass3_passed
    object_nsm_validator -->|exercises| scene_universe_fixture_passes
    object_nsm_validator -->|exercises| scene_contradiction_flagged
    object_nsm_validator ==>|governs| rule_determinism_boundary
    object_obsidian_plugin -->|exercises| scene_spec_validated_in_obsidian
    object_obsidian_plugin ==>|governs| rule_determinism_boundary
    object_obsidian_plugin -->|depends on| object_nsm_validator
    object_serialized_universe -->|exercises| scene_universe_serialized
    object_serialized_universe -->|exercises| scene_ai_context_injected
    object_serialized_universe -->|exercises| scene_summary_extracted
    object_serialized_universe -->|exercises| scene_narrative_reviewed
    object_serialized_universe -->|depends on| object_nsm_validator
    object_universe_graph -->|exercises| scene_node_authored
    object_universe_graph -->|exercises| scene_pass1_passed
    object_universe_graph -->|exercises| scene_pass2_passed
    object_universe_graph -->|exercises| scene_pass3_passed
    object_universe_graph -->|exercises| scene_universe_fixture_passes
    object_universe_graph -->|exercises| scene_contradiction_flagged
    object_universe_graph -->|exercises| scene_contradiction_resolved
    object_universe_graph ==>|governs| rule_scene_as_fixture
    object_universe_graph ==>|governs| rule_graph_flatness
    object_universe_graph ==>|governs| rule_contradiction_must_resolve
    object_universe_graph -->|depends on| object_node_schema
    scene_universe_serialized -->|precedes| scene_ai_context_injected
    scene_ai_context_injected -.-|contrasts| scene_contradiction_flagged
    scene_ai_context_injected ==>|governs| rule_determinism_boundary
    scene_narrative_reviewed -->|precedes| scene_architecture_brief_generated
    scene_architecture_brief_generated -.-|contrasts| scene_contradiction_flagged
    scene_architecture_brief_generated ==>|governs| rule_determinism_boundary
    scene_architecture_brief_generated ==>|governs| rule_scene_as_fixture
    scene_pass3_passed -->|precedes| scene_authoring_context_exported
    scene_authoring_context_exported ==>|governs| rule_determinism_boundary
    scene_contradiction_flagged -->|leads to| scene_contradiction_resolved
    scene_contradiction_flagged -.-|contrasts| scene_pass3_passed
    scene_contradiction_flagged ==>|governs| rule_contradiction_must_resolve
    scene_contradiction_flagged ==>|governs| rule_determinism_boundary
    scene_contradiction_flagged -->|precedes| scene_contradiction_resolved
    scene_contradiction_resolved ==>|governs| rule_contradiction_must_resolve
    scene_contradiction_resolved ==>|governs| rule_scene_as_fixture
    scene_universe_serialized -->|precedes| scene_gherkin_exported
    scene_gherkin_exported -.-|contrasts| scene_contradiction_flagged
    scene_gherkin_exported ==>|governs| rule_determinism_boundary
    scene_summary_extracted -->|precedes| scene_narrative_reviewed
    scene_narrative_reviewed -.-|contrasts| scene_contradiction_flagged
    scene_narrative_reviewed ==>|governs| rule_scene_as_fixture
    scene_narrative_reviewed -->|leads to| scene_architecture_brief_generated
    scene_schema_consulted -->|precedes| scene_node_authored
    scene_node_authored -->|leads to| scene_pass1_passed
    scene_node_authored ==>|governs| rule_scene_as_fixture
    scene_schema_consulted -->|precedes| scene_node_drafted_with_ai
    scene_node_drafted_with_ai -->|leads to| scene_pass1_passed
    scene_node_drafted_with_ai -.-|contrasts| scene_contradiction_flagged
    scene_node_drafted_with_ai ==>|governs| rule_determinism_boundary
    scene_node_drafted_with_ai ==>|governs| rule_scene_as_fixture
    scene_node_authored -->|precedes| scene_pass1_passed
    scene_pass1_passed -->|leads to| scene_pass2_passed
    scene_pass1_passed -.-|contrasts| scene_contradiction_flagged
    scene_pass1_passed ==>|governs| rule_determinism_boundary
    scene_pass1_passed ==>|governs| rule_scene_as_fixture
    scene_pass1_passed -->|precedes| scene_pass2_passed
    scene_pass2_passed -->|leads to| scene_pass3_passed
    scene_pass2_passed ==>|governs| rule_determinism_boundary
    scene_pass2_passed -->|precedes| scene_pass3_passed
    scene_pass3_passed -->|leads to| scene_universe_fixture_passes
    scene_pass3_passed -.-|contrasts| scene_contradiction_flagged
    scene_pass3_passed ==>|governs| rule_determinism_boundary
    scene_pass3_passed ==>|governs| rule_graph_flatness
    scene_schema_consulted -->|leads to| scene_node_authored
    scene_schema_consulted ==>|governs| rule_scene_as_fixture
    scene_schema_consulted ==>|governs| rule_determinism_boundary
    scene_node_authored -->|precedes| scene_spec_validated_in_obsidian
    scene_spec_validated_in_obsidian -.-|contrasts| scene_contradiction_flagged
    scene_spec_validated_in_obsidian ==>|governs| rule_determinism_boundary
    scene_spec_validated_in_obsidian ==>|governs| rule_scene_as_fixture
    scene_universe_serialized -->|precedes| scene_summary_extracted
    scene_summary_extracted -->|leads to| scene_narrative_reviewed
    scene_summary_extracted ==>|governs| rule_scene_as_fixture
    scene_pass3_passed -->|precedes| scene_universe_fixture_passes
    scene_universe_fixture_passes -->|leads to| scene_universe_serialized
    scene_universe_fixture_passes ==>|governs| rule_determinism_boundary
    scene_universe_fixture_passes -->|precedes| scene_universe_serialized
    scene_universe_serialized -->|leads to| scene_ai_context_injected
    scene_universe_serialized -->|leads to| scene_summary_extracted
    scene_universe_serialized ==>|governs| rule_determinism_boundary
    story_spec_authoring -->|precedes| story_ai_assisted_authoring
    story_ai_assisted_authoring -->|leads to| story_validation_driven_iteration
    story_ai_assisted_authoring -.-|contrasts| story_spec_authoring
    story_contradiction_resolution -.-|contrasts| story_validation_driven_iteration
    story_export_and_consume -->|precedes| story_delivery_export
    story_delivery_export -.-|contrasts| story_contradiction_resolution
    story_validation_driven_iteration -->|precedes| story_export_and_consume
    story_export_and_consume -->|leads to| story_stakeholder_handoff
    story_plugin_assisted_authoring -->|leads to| story_validation_driven_iteration
    story_plugin_assisted_authoring -.-|contrasts| story_spec_authoring
    story_spec_authoring -->|leads to| story_validation_driven_iteration
    story_export_and_consume -->|precedes| story_stakeholder_handoff
    story_stakeholder_handoff -->|leads to| story_ai_assisted_authoring
    story_spec_authoring -->|precedes| story_validation_driven_iteration
    story_validation_driven_iteration -->|leads to| story_export_and_consume
    story_validation_driven_iteration -.-|contrasts| story_contradiction_resolution

    %% ── STRUCTURAL EDGES (scenes[], rules[] fields) ──

    story_ai_assisted_authoring ---|contains| scene_node_drafted_with_ai
    story_contradiction_resolution ---|contains| scene_contradiction_flagged
    story_contradiction_resolution ---|contains| scene_contradiction_resolved
    story_delivery_export ---|contains| scene_gherkin_exported
    story_export_and_consume ---|contains| scene_universe_serialized
    story_export_and_consume ---|contains| scene_ai_context_injected
    story_plugin_assisted_authoring ---|contains| scene_spec_validated_in_obsidian
    story_spec_authoring ---|contains| scene_schema_consulted
    story_spec_authoring ---|contains| scene_node_authored
    story_spec_authoring ---|contains| scene_pass1_passed
    story_stakeholder_handoff ---|contains| scene_summary_extracted
    story_stakeholder_handoff ---|contains| scene_narrative_reviewed
    story_stakeholder_handoff ---|contains| scene_architecture_brief_generated
    story_validation_driven_iteration ---|contains| scene_pass2_passed
    story_validation_driven_iteration ---|contains| scene_pass3_passed
    story_validation_driven_iteration ---|contains| scene_universe_fixture_passes

    %% ── CLASS ASSIGNMENTS ──
    class character_engineering_lead character
    class character_spec_author character
    class location_authoring_environment location
    class location_review_session location
    class location_serialized_output location
    class location_validation_pipeline location
    class object_authoring_context object
    class object_execution_connectors object
    class object_llm_authoring_layer object
    class object_node_schema object
    class object_nsm_validator object
    class object_obsidian_plugin object
    class object_serialized_universe object
    class object_universe_graph object
    class rule_contradiction_must_resolve rule
    class rule_determinism_boundary rule
    class rule_graph_flatness rule
    class rule_scene_as_fixture rule
    class scene_ai_context_injected scene
    class scene_architecture_brief_generated scene
    class scene_authoring_context_exported scene
    class scene_contradiction_flagged adversarial
    class scene_contradiction_resolved scene
    class scene_gherkin_exported scene
    class scene_narrative_reviewed scene
    class scene_node_authored scene
    class scene_node_drafted_with_ai scene
    class scene_pass1_passed scene
    class scene_pass2_passed scene
    class scene_pass3_passed scene
    class scene_schema_consulted scene
    class scene_spec_validated_in_obsidian scene
    class scene_summary_extracted scene
    class scene_universe_fixture_passes scene
    class scene_universe_serialized scene
    class story_ai_assisted_authoring story
    class story_contradiction_resolution story
    class story_delivery_export story
    class story_export_and_consume story
    class story_plugin_assisted_authoring story
    class story_spec_authoring story
    class story_stakeholder_handoff story
    class story_validation_driven_iteration story
```

---

## Causal Spine — Scenes & Stories Only

Filtered to `scene` and `story` nodes, causal connections only (`follows_from`, `leads_to`, `contrasts_with`, `foreshadows`). This is the plot graph of Story Complete's own development workflow.

Reading it left-to-right: the author consults the schema → authors a node → passes validation → the universe serializes → is consumed by agents or handed off to stakeholders. `scene.contradiction-flagged` (red) is the adversarial branch that can interrupt at every stage.

```mermaid
graph TD

    classDef story     fill:#2563eb,color:#fff,stroke:#1d4ed8
    classDef scene     fill:#16a34a,color:#fff,stroke:#15803d
    classDef adversarial fill:#dc2626,color:#fff,stroke:#b91c1c
    classDef character fill:#7c3aed,color:#fff,stroke:#6d28d9
    classDef location  fill:#d97706,color:#fff,stroke:#b45309
    classDef object    fill:#0891b2,color:#fff,stroke:#0e7490
    classDef rule      fill:#be123c,color:#fff,stroke:#9f1239
    classDef condition fill:#64748b,color:#fff,stroke:#475569
    classDef arc       fill:#166534,color:#fff,stroke:#14532d

    %% ── STORY ──
    story_ai_assisted_authoring(["story.ai-assisted-authoring
(core-journey)"])
    story_contradiction_resolution(["story.contradiction-resolution
(recovery, adversarial)"])
    story_delivery_export(["story.delivery-export
(core-journey)"])
    story_export_and_consume(["story.export-and-consume
(core-journey)"])
    story_plugin_assisted_authoring(["story.plugin-assisted-authoring
(core-journey)"])
    story_spec_authoring(["story.spec-authoring
(onboarding)"])
    story_stakeholder_handoff(["story.stakeholder-handoff
(core-journey)"])
    story_validation_driven_iteration(["story.validation-driven-iteration
(core-journey)"])

    %% ── SCENE ──
    scene_ai_context_injected["scene.ai-context-injected
(resolution, happy-path)"]
    scene_architecture_brief_generated["scene.architecture-brief-generated
(resolution, happy-path)"]
    scene_authoring_context_exported["scene.authoring-context-exported
(threshold)"]
    scene_contradiction_flagged["scene.contradiction-flagged
(standard, adversarial)"]
    scene_contradiction_resolved["scene.contradiction-resolved
(resolution, happy-path)"]
    scene_gherkin_exported["scene.gherkin-exported
(threshold, happy-path)"]
    scene_narrative_reviewed["scene.narrative-reviewed
(standard, happy-path)"]
    scene_node_authored["scene.node-authored
(standard)"]
    scene_node_drafted_with_ai["scene.node-drafted-with-ai
(threshold, happy-path)"]
    scene_pass1_passed["scene.pass1-passed
(resolution, happy-path)"]
    scene_pass2_passed["scene.pass2-passed
(threshold)"]
    scene_pass3_passed["scene.pass3-passed
(standard)"]
    scene_schema_consulted["scene.schema-consulted
(threshold)"]
    scene_spec_validated_in_obsidian["scene.spec-validated-in-obsidian
(threshold, happy-path)"]
    scene_summary_extracted["scene.summary-extracted
(threshold)"]
    scene_universe_fixture_passes["scene.universe-fixture-passes
(resolution, happy-path)"]
    scene_universe_serialized["scene.universe-serialized
(threshold)"]

    %% ── EDGES (from front-matter connections only) ──

    scene_universe_serialized -->|precedes| scene_ai_context_injected
    scene_ai_context_injected -.-|contrasts| scene_contradiction_flagged
    scene_narrative_reviewed -->|precedes| scene_architecture_brief_generated
    scene_architecture_brief_generated -.-|contrasts| scene_contradiction_flagged
    scene_pass3_passed -->|precedes| scene_authoring_context_exported
    scene_contradiction_flagged -->|leads to| scene_contradiction_resolved
    scene_contradiction_flagged -.-|contrasts| scene_pass3_passed
    scene_contradiction_flagged -->|precedes| scene_contradiction_resolved
    scene_universe_serialized -->|precedes| scene_gherkin_exported
    scene_gherkin_exported -.-|contrasts| scene_contradiction_flagged
    scene_summary_extracted -->|precedes| scene_narrative_reviewed
    scene_narrative_reviewed -.-|contrasts| scene_contradiction_flagged
    scene_narrative_reviewed -->|leads to| scene_architecture_brief_generated
    scene_schema_consulted -->|precedes| scene_node_authored
    scene_node_authored -->|leads to| scene_pass1_passed
    scene_schema_consulted -->|precedes| scene_node_drafted_with_ai
    scene_node_drafted_with_ai -->|leads to| scene_pass1_passed
    scene_node_drafted_with_ai -.-|contrasts| scene_contradiction_flagged
    scene_node_authored -->|precedes| scene_pass1_passed
    scene_pass1_passed -->|leads to| scene_pass2_passed
    scene_pass1_passed -.-|contrasts| scene_contradiction_flagged
    scene_pass1_passed -->|precedes| scene_pass2_passed
    scene_pass2_passed -->|leads to| scene_pass3_passed
    scene_pass2_passed -->|precedes| scene_pass3_passed
    scene_pass3_passed -->|leads to| scene_universe_fixture_passes
    scene_pass3_passed -.-|contrasts| scene_contradiction_flagged
    scene_schema_consulted -->|leads to| scene_node_authored
    scene_node_authored -->|precedes| scene_spec_validated_in_obsidian
    scene_spec_validated_in_obsidian -.-|contrasts| scene_contradiction_flagged
    scene_universe_serialized -->|precedes| scene_summary_extracted
    scene_summary_extracted -->|leads to| scene_narrative_reviewed
    scene_pass3_passed -->|precedes| scene_universe_fixture_passes
    scene_universe_fixture_passes -->|leads to| scene_universe_serialized
    scene_universe_fixture_passes -->|precedes| scene_universe_serialized
    scene_universe_serialized -->|leads to| scene_ai_context_injected
    scene_universe_serialized -->|leads to| scene_summary_extracted
    story_spec_authoring -->|precedes| story_ai_assisted_authoring
    story_ai_assisted_authoring -->|leads to| story_validation_driven_iteration
    story_ai_assisted_authoring -.-|contrasts| story_spec_authoring
    story_contradiction_resolution -.-|contrasts| story_validation_driven_iteration
    story_export_and_consume -->|precedes| story_delivery_export
    story_delivery_export -.-|contrasts| story_contradiction_resolution
    story_validation_driven_iteration -->|precedes| story_export_and_consume
    story_export_and_consume -->|leads to| story_stakeholder_handoff
    story_plugin_assisted_authoring -->|leads to| story_validation_driven_iteration
    story_plugin_assisted_authoring -.-|contrasts| story_spec_authoring
    story_spec_authoring -->|leads to| story_validation_driven_iteration
    story_export_and_consume -->|precedes| story_stakeholder_handoff
    story_stakeholder_handoff -->|leads to| story_ai_assisted_authoring
    story_spec_authoring -->|precedes| story_validation_driven_iteration
    story_validation_driven_iteration -->|leads to| story_export_and_consume
    story_validation_driven_iteration -.-|contrasts| story_contradiction_resolution

    %% ── STRUCTURAL EDGES (scenes[], rules[] fields) ──

    story_ai_assisted_authoring ---|contains| scene_node_drafted_with_ai
    story_contradiction_resolution ---|contains| scene_contradiction_flagged
    story_contradiction_resolution ---|contains| scene_contradiction_resolved
    story_delivery_export ---|contains| scene_gherkin_exported
    story_export_and_consume ---|contains| scene_universe_serialized
    story_export_and_consume ---|contains| scene_ai_context_injected
    story_plugin_assisted_authoring ---|contains| scene_spec_validated_in_obsidian
    story_spec_authoring ---|contains| scene_schema_consulted
    story_spec_authoring ---|contains| scene_node_authored
    story_spec_authoring ---|contains| scene_pass1_passed
    story_stakeholder_handoff ---|contains| scene_summary_extracted
    story_stakeholder_handoff ---|contains| scene_narrative_reviewed
    story_stakeholder_handoff ---|contains| scene_architecture_brief_generated
    story_validation_driven_iteration ---|contains| scene_pass2_passed
    story_validation_driven_iteration ---|contains| scene_pass3_passed
    story_validation_driven_iteration ---|contains| scene_universe_fixture_passes

    %% ── CLASS ASSIGNMENTS ──
    class scene_ai_context_injected scene
    class scene_architecture_brief_generated scene
    class scene_authoring_context_exported scene
    class scene_contradiction_flagged adversarial
    class scene_contradiction_resolved scene
    class scene_gherkin_exported scene
    class scene_narrative_reviewed scene
    class scene_node_authored scene
    class scene_node_drafted_with_ai scene
    class scene_pass1_passed scene
    class scene_pass2_passed scene
    class scene_pass3_passed scene
    class scene_schema_consulted scene
    class scene_spec_validated_in_obsidian scene
    class scene_summary_extracted scene
    class scene_universe_fixture_passes scene
    class scene_universe_serialized scene
    class story_ai_assisted_authoring story
    class story_contradiction_resolution story
    class story_delivery_export story
    class story_export_and_consume story
    class story_plugin_assisted_authoring story
    class story_spec_authoring story
    class story_stakeholder_handoff story
    class story_validation_driven_iteration story
```

---

## What the self-model graph reveals

Reading the full graph, three structural patterns are visible — all from front-matter alone:

**1. `rule.determinism-boundary` governs almost everything.**  
Every object and most scenes carry a `rules_in_effect: [rule.determinism-boundary]` edge. The rule is declared once; the graph makes its scope machine-visible.

**2. `scene.contradiction-flagged` (red) is the universal adversarial branch.**  
It contrasts with `scene.pass3-passed`, `scene.ai-context-injected`, `scene.gherkin-exported`, `scene.node-drafted-with-ai`, `scene.narrative-reviewed`, and `scene.spec-validated-in-obsidian`. Any happy-path scene has contradiction-flagging as its shadowed opposite. The graph shows this pattern across all stories simultaneously — something a prose document cannot.

**3. `object.nsm-validator` is the dependency hub.**  
`object.authoring-context`, `object.serialized-universe`, and `object.obsidian-plugin` all declare `depends_on: [object.nsm-validator]`. The validator is the load-bearing object. If it changes, all three downstream objects are affected — and that blast radius is visible in the front-matter graph before any code is touched.
