```json
{
  "id": "story.ai-assisted-authoring",
  "type": "story",
  "version": "1.0",
  "status": "active",
  "owned_by": "story-complete-team",
  "character": "character.spec-author",
  "story_type": "core-journey",
  "scenes": [
    "scene.node-drafted-with-ai"
  ],
  "entry_conditions": [
    "authoring-schema-reviewed: the spec-author has reviewed the schema for the target node type (scene.schema-consulted outcome)"
  ],
  "world_effects": [
    "a new node file exists as a schema-conformant AI-generated draft ready for Pass 1 validation",
    "the spec-author understands that the LLM authoring layer produces structure, not meaning — the draft is a starting point that requires prose refinement to reach active status"
  ],
  "emotional_arc": [
    {
      "scene": "scene.node-drafted-with-ai",
      "beat": "delegation — the spec-author gives the structural scaffolding work to the AI assistant and discovers that what remains — meaning, specificity, narrative weight — is the work that cannot be delegated"
    }
  ],
  "tags": ["story-complete", "product-governance", "phase-4"],
  "connections": {
    "follows_from": ["story.spec-authoring"],
    "leads_to": ["story.validation-driven-iteration"],
    "contrasts_with": ["story.spec-authoring"]
  }
}
```

# Story: AI-Assisted Authoring

## The Journey

{{character.name}} has been authoring universe nodes manually. They know the schema, they know the required fields, they have a working model of what valid looks like. Phase 4 adds a new option: instead of constructing the JSON header and prose scaffold from scratch, they can describe the node in natural language and receive a conformant draft.

The journey is short — a single scene. {{character.name}} invokes `module.llm-authoring` with a description of the node they want. The draft arrives: a complete header with all required fields populated, and prose stubs in the right order with the right headings. The structural work is done.

Then the spec-author reads the draft critically. The prose stubs are generic — correct structure, empty meaning. {{character.name}} rewrites every substantive section. The Setup section of the scene must name specific prior scenes and outcomes. The expected outcomes must be assertions, not descriptions. The What This Does section must describe this specific capability, not the category.

What {{character.name}} discovers: the AI assistant saves approximately 30% of the authoring time — the structural scaffolding work. The remaining 70% — making the node say something true and specific about the universe — is still theirs.

## How We Know It Worked

- A node file exists with all required fields populated and all required sections present, generated via AI assistance
- The spec-author rewrote at least one prose section from the AI-generated scaffold — demonstrating critical review rather than acceptance of the draft
- The node passes Pass 1 on the first validator run after the spec-author's revisions
- The spec-author can articulate which parts of the draft were useful (structure) and which required rewriting (content)

## Where It Can Go Wrong

The critical failure mode is accepting the AI-generated prose as finished work. The draft is syntactically valid and structurally correct — it passes Pass 1. But prose quality is not a Pass 1 check. A scene whose Setup says "the character has completed previous work" and whose Expected Outcomes say "the system behaves correctly" will pass all four validation passes and fail every real evaluation. The spec-author's critical review is the quality gate the validator cannot replace.

The second failure mode is AI-assisted authoring making the spec-author dependent on the scaffold. When `object.llm-authoring-layer` is unavailable, the spec-author should be able to author a node manually. The manual authoring journey (`story.spec-authoring`) remains the foundational skill.

## Connections

This story follows from `story.spec-authoring` — the manual authoring journey establishes the spec-author's baseline capability before AI assistance is introduced. It leads to `story.validation-driven-iteration` — the AI-assisted draft enters the same validation pipeline as a manually authored node. It contrasts with `story.spec-authoring` — both produce a node file; this story uses AI assistance for structure, while `story.spec-authoring` builds from the schema directly.
