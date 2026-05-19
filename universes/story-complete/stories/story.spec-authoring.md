```json
{
  "id": "story.spec-authoring",
  "type": "story",
  "version": "1.0",
  "status": "active",
  "owned_by": "story-complete-team",
  "character": "character.spec-author",
  "story_type": "onboarding",
  "scenes": [
    "scene.schema-consulted",
    "scene.node-authored",
    "scene.pass1-passed"
  ],
  "entry_conditions": [],
  "world_effects": [
    "spec-author has consulted the schema and understands the required fields for their target node type",
    "at least one new node exists in the universe directory and passes schema conformance"
  ],
  "emotional_arc": [
    {
      "scene": "scene.schema-consulted",
      "beat": "orientation — the spec-author discovers the schema is a contract, not a style guide; uncertainty gives way to a working model of what valid looks like"
    },
    {
      "scene": "scene.node-authored",
      "beat": "commitment — writing the node is placing a bet; every field filled in is an assertion the validator will evaluate"
    },
    {
      "scene": "scene.pass1-passed",
      "beat": "confirmation — Pass 1 green means the structural contract was met; the investment in reading the schema was not wasted"
    }
  ],
  "tags": ["story-complete", "product-governance"],
  "connections": {
    "leads_to": ["story.validation-driven-iteration"]
  }
}
```

# Story: Spec Authoring

## The Journey

{{character.name}} is authoring their first Story Complete universe. They have a product they want to spec — or a game campaign, or a curriculum — and they have chosen Story Complete as the modelling tool. They know the methodology in broad terms but have not yet authored a node.

The journey begins at the schema. Before writing anything, {{character.name}} reads `nsm/meta.schema.yaml` and `nsm/meta.connection-types.yaml` for the node type they are about to author. The schema is not documentation — it is the contract that determines whether their node will pass Pass 1. They read the required fields, the allowed values, the required prose sections.

They author the node. JSON header first — id, type, version, status, owned_by, and whatever type-specific required fields apply. Then the prose sections, in order. The Setup section for a scene is written specifically enough to serve as a test fixture input: not "the character has done some things" but a precise description of what state the world is in when this scene begins.

They run the validator. Pass 1 evaluates every JSON header. It returns PASS.

The structural contract has been met. The node is valid. The first step of the spec is done.

## How We Know It Worked

- The spec-author can author any node type correctly on the first run, without consulting the schema mid-authoring
- At least one node file exists in the universe directory and passes Pass 1 with no failures
- The authored node's prose sections are substantive — not placeholder text, not schema scaffolding
- The spec-author understands the relationship between the schema and the validator: the schema defines what valid looks like; the validator enforces it

## Where It Can Go Wrong

The most common failure in this story is misremembering a required field. The spec-author reads the character schema, begins authoring, and discovers mid-prose that they forgot `owned_by`. Recoverable. The less recoverable failure is authoring a universe full of nodes that are structurally correct but narratively thin — the prose sections are scaffolding, the Setup sections are vague, and the Expected Outcomes are not assertions but descriptions. Pass 1 passes this universe. The real failure mode is discovered in the review session.

## Connections

This story leads to `story.validation-driven-iteration` — once schema conformance is established, the deeper validation work begins.
