```json
{
  "id": "scene.schema-consulted",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "story-complete-team",
  "primary_character": "character.spec-author",
  "location": "location.authoring-environment",
  "object": "object.node-schema",
  "scene_type": "threshold",
  "pass_threshold": 0.9,
  "prominence": "major",
  "character_state": {
    "emotional": "anxious",
    "expectation": "The schema will be complex and the required fields will be non-obvious",
    "fear": "Authoring nodes that seem correct but fail Pass 1 because an obscure required field was missed"
  },
  "character_state_after": {
    "emotional": "confident",
    "shift": "The required fields and valid values are legible; authoring can begin with a clear model of what valid looks like"
  },
  "world_change": [
    {
      "id": "authoring-schema-reviewed",
      "description": "The spec-author has read meta.schema.yaml and meta.connection-types.yaml for the node type they are about to author and understands the required fields, valid values, and required prose sections",
      "outcome_type": "state-change"
    }
  ],
  "tags": [
    "story-complete",
    "product-governance",
    "happy-path"
  ],
  "expected_outcomes": [
    {
      "id": "scene.schema-consulted/o1",
      "outcome": "**{{character.name}} can name every required field for the node type they plan to author** \u2014 they should not need to re-consult the schema for required fields mid-authoring."
    },
    {
      "id": "scene.schema-consulted/o2",
      "outcome": "**{{character.name}} can name the required prose sections for the node type** \u2014 the section headers must be correct for Pass 1 to pass."
    },
    {
      "id": "scene.schema-consulted/o3",
      "outcome": "**{{character.name}} understands the id prefix pattern for the node type** \u2014 a character node whose id starts with `scene.` fails Pass 1 immediately."
    },
    {
      "id": "scene.schema-consulted/o4",
      "outcome": "**{{character.name}} understands the directionality of at least `follows_from` and `leads_to`** \u2014 these are the most commonly misused connection types."
    }
  ],
  "connections": {
    "leads_to": [
      "scene.node-authored"
    ],
    "rules_in_effect": [
      "rule.scene-as-fixture",
      "rule.determinism-boundary"
    ]
  }
}
```

# Scene: Schema Consulted

## Setup

{{character.name}} is about to author their first node for a new universe. They know what they want to spec — a character, a location, an object — but they do not know what fields are required, what values are valid, or what the prose sections should contain.

The rule is explicit: never infer a schema from an example file. Always read `nsm/meta.schema.yaml` and `nsm/meta.connection-types.yaml` before authoring a new node. {{character.name}} opens the schema.

They have not run the validator yet. They are in `location.authoring-environment` with no node files in the universe directory. This is the beginning.

## The Interaction

{{character.name}} opens `nsm/meta.schema.yaml` and navigates to the node type they plan to author. They read the `required_header_fields` section: the ID pattern, the required fields, the allowed values. They read the `required_narrative_sections` section: the prose skeleton the node type is expected to fill. No pass reads that field today, so it shapes the node rather than gating it — but for a scene the skeleton is the test (Rule #2), so a scene that skips it ships without one. They read the `connections_block` section: which connection types are available and what they mean.

They check `nsm/meta.connection-types.yaml` for the edge types relevant to their node: `follows_from`, `leads_to`, `contrasts_with`. They understand the directional semantics: `follows_from` on a scene means another scene enabled this one; the validator reverses this to `leads_to` in edge construction.

The schema is not a style guide — it is a contract. {{character.name}} does not skim it. They read it with the specific question: what must be true for a node of this type to pass Pass 1?

## Expected Outcomes

- **{{character.name}} can name every required field for the node type they plan to author** — they should not need to re-consult the schema for required fields mid-authoring.
- **{{character.name}} can name the required prose sections for the node type** — the section headers must be correct for Pass 1 to pass.
- **{{character.name}} understands the id prefix pattern for the node type** — a character node whose id starts with `scene.` fails Pass 1 immediately.
- **{{character.name}} understands the directionality of at least `follows_from` and `leads_to`** — these are the most commonly misused connection types.

## When It Goes Wrong

**{{character.name}} skips the schema and infers from an example.** They open an existing node from another universe and model their node on it. The example may be from a different schema version, may use optional fields that appear required, or may omit optional fields that this universe needs. Pass 1 catches the discrepancy. {{character.name}} returns here.

**{{character.name}} reads the schema for the wrong node type.** They want to author a scene but read the character schema. They begin authoring and discover the mismatch when they look for `primary_character` in the schema they have open. Minor frustration; recoverable.

**The schema is at a version the author has not seen before.** A recent schema update (e.g., v1.3 adding `character_state`) introduced fields the author has not encountered. They author a scene without `character_state` when the universe's emotional arc assertions require it. The scene passes Pass 1 (field is optional) but fails Pass 4. {{character.name}} returns to the schema.

## World Change

After this scene completes, {{character.name}} holds a current working model of what a valid node of their target type looks like. This model may be revised if the schema is more complex than anticipated, but the revision happens in the authoring session, not in a failed Pass 1 run.

`object.node-schema` outcome `authoring-schema-reviewed` is produced.

## Connections

This is the threshold scene for `story.spec-authoring`. It leads directly to `scene.node-authored`.
