```json
{
  "id": "scene.node-drafted-with-ai",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "story-complete-team",
  "primary_character": "character.spec-author",
  "location": "location.authoring-environment",
  "object": "object.llm-authoring-layer",
  "scene_type": [
    "threshold",
    "happy-path",
    "resolution"
  ],
  "pass_threshold": 0.85,
  "prominence": "major",
  "preconditions": [
    "authoring-schema-reviewed: the spec-author has consulted the schema for the target node type and knows the required fields, valid values, and required prose sections (scene.schema-consulted outcome)"
  ],
  "character_state": {
    "emotional": "curious",
    "expectation": "The AI assistant will produce a node draft that is structurally correct and requires only prose refinement \u2014 the header fields will be right, the section stubs will be in the right order",
    "fear": "The generated draft will be generically correct but contextually thin \u2014 valid structure, placeholder meaning, and prose that could apply to any product rather than this specific universe"
  },
  "character_state_after": {
    "emotional": "interested",
    "shift": "The draft is a starting point, not a finished node \u2014 the AI saved the structural scaffolding work; the spec-author still owns the meaning, the specificity, and the narrative weight"
  },
  "world_change": [
    {
      "id": "draft-produced",
      "description": "A new node file exists with a schema-conformant JSON header and all required prose sections, generated via module.llm-authoring from the spec-author's natural-language description",
      "outcome_type": "signal"
    },
    {
      "id": "authoring-delegation-understood",
      "description": "The spec-author has identified at least one prose section in the AI-generated draft that requires substantive rewriting \u2014 confirming that the draft is a starting point and the spec-author remains the author of meaning",
      "outcome_type": "explanation"
    }
  ],
  "tags": [
    "story-complete",
    "product-governance",
    "phase-4"
  ],
  "expected_outcomes": [
    {
      "id": "scene.node-drafted-with-ai/o1",
      "outcome": "**The generated draft has all required fields populated with syntactically valid values** \u2014 no empty required fields, no invalid enum values."
    },
    {
      "id": "scene.node-drafted-with-ai/o2",
      "outcome": "**The generated draft has all required prose sections with correct headings** \u2014 the section structure matches the schema's `required_narrative_sections` for this node type."
    },
    {
      "id": "scene.node-drafted-with-ai/o3",
      "outcome": "**The spec-author can identify at least one specific prose section that requires substantial rewriting** \u2014 confirming the draft is a starting point and the spec-author is applying critical review rather than accepting the output as finished."
    },
    {
      "id": "scene.node-drafted-with-ai/o4",
      "outcome": "**The spec-author does not need to add or rename required fields** \u2014 the module's structural scaffolding was correct; the spec-author's additions were content, not schema corrections."
    }
  ],
  "connections": {
    "follows_from": [
      "scene.schema-consulted"
    ],
    "leads_to": [
      "scene.pass1-passed"
    ],
    "contrasts_with": [],
    "rules_in_effect": [
      "rule.determinism-boundary",
      "rule.scene-as-fixture"
    ]
  }
}
```

# Scene: Node Drafted with AI

## Setup

{{character.name}} has consulted the schema (`scene.schema-consulted` outcome `authoring-schema-reviewed`). They know the required fields, the valid values, the required prose sections, and the ID prefix for the target node type. They have decided to use the LLM authoring layer (`object.llm-authoring-layer`) to generate the initial draft rather than authoring the header manually.

The universe directory exists. No file for the target node exists yet. The spec-author has a clear natural-language description of the node they want to author: what it is, what it does, how it connects to the rest of the universe.

## The Interaction

{{character.name}} invokes `module.llm-authoring`. They provide the node type, the natural-language description, and any known field values (character name, location name for a scene, rule category for a rule). The module reads the schema for the target node type — required fields, allowed values, required prose sections — and generates a draft.

The draft arrives as a complete markdown file: a JSON header with all required fields populated, and a prose scaffold with the correct section headings and intent-level content. The spec-author reads it critically.

The spec-author evaluates three things in order:

First: **structural correctness**. Are the required fields present? Are the values from the allowed set? Is the ID prefix right? Structural errors are easy to spot and fix before running the validator.

Second: **field values**. Are the generated values plausible or generic? `status: "draft"` is correct. `owned_by: "story-complete-team"` is correct. But `tags: ["story-complete"]` may be incomplete — the spec-author adds the phase tag. The generated header is a starting point, not a finished contract.

Third: **prose quality**. The prose scaffold contains intent-level sentences: "Describe what this character wants here." or "What this object does not do:". The spec-author replaces every placeholder with specific, grounded content. A scene's Setup section must name specific prior scenes and outcomes, not generic state descriptions. An object's "What This Does" section must describe this specific capability, not the category of capability.

The spec-author rewrites the prose, saves the file, and proceeds to `scene.pass1-passed`.

## Expected Outcomes

- **The generated draft has all required fields populated with syntactically valid values** — no empty required fields, no invalid enum values. `severity: blocking`
- **The generated draft has all required prose sections with correct headings** — the section structure matches the schema's `required_narrative_sections` for this node type. `severity: blocking`
- **The spec-author can identify at least one specific prose section that requires substantial rewriting** — confirming the draft is a starting point and the spec-author is applying critical review rather than accepting the output as finished. `severity: warning`
- **The spec-author does not need to add or rename required fields** — the module's structural scaffolding was correct; the spec-author's additions were content, not schema corrections. `severity: warning`

## When It Goes Wrong

**The module uses an invalid status value.** The generated header contains `"status": "in-progress"` — not in the allowed set. Pass 1 will catch this, but the spec-author catches it first in review. They correct the value to `"status": "draft"` before running the validator.

**The module generates a generic prose scaffold.** The "## What This Does" section reads: "This object provides functionality for the system." The spec-author recognises this as a failure of the module's context-reading — it produced plausible structure but no content. The spec-author rewrites the section from scratch, using the natural-language description they provided as the starting material.

**The module misidentifies the required prose sections.** It generates a scene with a "## Description" section instead of "## Setup". The spec-author knows the required sections from `scene.schema-consulted` and corrects the heading. This is a model error, not a fatal failure — it costs ten seconds to fix.

**The spec-author accepts the draft without revision.** The generated prose is generic but plausible. The spec-author approves it and runs the validator. Pass 1 passes. Pass 3 eventually surfaces incoherence: the scene's setup section does not reference specific prior outcomes, the expected outcomes are not assertions but descriptions. The spec-author must return and rewrite the prose. The time cost of undetected generic prose is higher than the time cost of critical review at authoring time.

## World Change

After this scene, `object.llm-authoring-layer` has produced a node draft. The outcome `draft-produced` is set: a file exists with a complete header and prose scaffold. The draft is not yet validated — the file exists but its correctness has not been confirmed by Pass 1. The authoring journey continues to `scene.pass1-passed`.

## Connections

This scene follows from `scene.schema-consulted` (schema review is a prerequisite for AI-assisted authoring — the spec-author must know the target schema well enough to evaluate the draft) and leads to `scene.pass1-passed`. It contrasts with `scene.contradiction-flagged` — the adversarial counterpart where the spec's incoherence surfaces.
