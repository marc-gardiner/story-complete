```json
{
  "id": "scene.node-authored",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "story-complete-team",
  "primary_character": "character.spec-author",
  "location": "location.authoring-environment",
  "object": "object.universe-graph",
  "scene_type": "standard",
  "pass_threshold": 0.9,
  "prominence": "major",
  "preconditions": [
    {
      "source": "scene.schema-consulted",
      "outcome": "authoring-schema-reviewed"
    }
  ],
  "character_state": {
    "emotional": "interested",
    "expectation": "The node file will be structurally complete and will pass Pass 1 on the first run",
    "fear": "Missing a required field or using an invalid value for a field whose allowed set is non-obvious"
  },
  "character_state_after": {
    "emotional": "optimistic",
    "shift": "The node file exists and is complete according to the schema consulted; whether it passes validation is the next question"
  },
  "world_change": [
    {
      "id": "node-authored",
      "description": "At least one new node file exists in the universe directory with a complete JSON header and all required prose sections for its type",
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
      "id": "scene.node-authored/o1",
      "outcome": "**The node file has all required fields populated with valid values** \u2014 no empty required fields, no invalid enum values."
    },
    {
      "id": "scene.node-authored/o2",
      "outcome": "**The node file has all required prose sections** \u2014 correct header text, content present, not placeholder."
    },
    {
      "id": "scene.node-authored/o3",
      "outcome": "**All node IDs referenced in `connections` exist as files in the universe** \u2014 no forward references to nodes not yet authored."
    },
    {
      "id": "scene.node-authored/o4",
      "outcome": "**The `id` field matches the file prefix and the kebab-case filename** \u2014 `character.spec-author` in a file named `character.spec-author.md`."
    },
    {
      "id": "scene.node-authored/o5",
      "outcome": "**The prose in the Setup section is specific enough to serve as a fixture input** \u2014 not \"the character has done some things\" but a reference to specific prior scenes, outcomes, or world-state conditions."
    }
  ],
  "connections": {
    "follows_from": [
      "scene.schema-consulted"
    ],
    "leads_to": [
      "scene.pass1-passed"
    ],
    "rules_in_effect": [
      "rule.scene-as-fixture",
      "rule.schema-conformance"
    ]
  }
}
```

# Scene: Node Authored

## Setup

{{character.name}} has consulted the schema (`scene.schema-consulted` outcome `authoring-schema-reviewed`). They know the required fields, the valid values, the required prose sections, and the ID prefix. They are now authoring the node file.

The universe directory exists but is empty, or contains only the nodes authored in earlier sessions. This session adds one new node. The file is being written.

## The Interaction

{{character.name}} creates a new markdown file with the correct filename pattern: `{prefix}.{kebab-case-name}.md`. They open a JSON code block, write the header with the required fields, and populate the values: id (matching the prefix and filename), type, version, status, owned_by, and any required type-specific fields.

They work through the required prose sections in order, writing each one. The prose is substantive — not placeholder text, but real content that describes the character, location, object, scene, or rule being specified. The Setup section (for a scene) is written specifically enough to serve as a test fixture input.

They check the connection IDs they declare in the `connections` block against existing node files in the universe. If a target node does not yet exist, they either leave the connection out (and add it later) or author the target node next. They do not leave a reference to a non-existent node — that is a Pass 2 failure.

The file is saved. The node is ready for the validator.

## Expected Outcomes

- **The node file has all required fields populated with valid values** — no empty required fields, no invalid enum values. `severity: blocking`
- **The node file has all required prose sections** — correct header text, content present, not placeholder. `severity: blocking`
- **All node IDs referenced in `connections` exist as files in the universe** — no forward references to nodes not yet authored. `severity: blocking`
- **The `id` field matches the file prefix and the kebab-case filename** — `character.spec-author` in a file named `character.spec-author.md`. `severity: blocking`
- **The prose in the Setup section is specific enough to serve as a fixture input** — not "the character has done some things" but a reference to specific prior scenes, outcomes, or world-state conditions. `severity: warning`

## When It Goes Wrong

**A required field is missing.** The `owned_by` field is omitted on a scene node. Pass 1 fails: "scene.X missing required field: owned_by." {{character.name}} adds the field and re-runs. Recoverable in under a minute.

**An invalid status value is used.** The author writes `status: "in-progress"` — not in the allowed list (`stub`, `draft`, `active`, `deprecated`). Pass 1 fails with an enum violation. {{character.name}} corrects the value.

**A connection references a node not yet authored.** The scene declares `"rules_in_effect": ["rule.response-latency"]` but `rule.response-latency.md` does not exist yet. Pass 2 will fail. If the author catches this in the authoring environment before running the validator, they either author the rule node next or remove the reference for now. If they do not catch it, Pass 2 reports the broken reference.

**The prose Setup section is too vague.** The Setup says "the character has completed previous steps." This passes Pass 1 (no structural check on prose quality) but fails the authoring standard — it cannot serve as a fixture input. The spec-author must make the input state specific: which scene's outcome, which world-state condition.

## World Change

After this scene completes, `object.universe-graph` has at least one new node file. The graph is not yet validated — the file exists but its correctness is unconfirmed. The outcome `node-authored` is produced: a file exists with a complete header and prose.

## Connections

This scene follows from `scene.schema-consulted` and leads to `scene.pass1-passed`.
