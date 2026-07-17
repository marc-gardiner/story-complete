```json
{
  "id": "scene.ai-context-injected",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "story-complete-team",
  "primary_character": "character.spec-author",
  "location": "location.serialized-output",
  "object": "object.serialized-universe",
  "scene_type": [
    "resolution",
    "happy-path"
  ],
  "pass_threshold": 0.85,
  "prominence": "major",
  "preconditions": [
    {
      "source": "scene.universe-serialized",
      "outcome": "export-produced"
    }
  ],
  "character_state": {
    "emotional": "curious",
    "expectation": "The AI tool will read the universe JSON and produce output grounded in the spec rather than in its general knowledge of similar products",
    "fear": "The AI tool will produce generic output despite having the universe in context \u2014 treating the JSON as background noise rather than authoritative input"
  },
  "character_state_after": {
    "emotional": "excited",
    "shift": "The AI output is grounded \u2014 it names specific scenes, references specific world_change outcomes, and produces artifacts that could only have been derived from this universe; the spec has become an input to machine reasoning"
  },
  "world_change": [
    {
      "id": "ai-context-ready",
      "description": "The serialized universe JSON has been injected into an AI tool's context window; the tool has acknowledged the universe structure and is ready to respond to queries grounded in the spec",
      "outcome_type": "state-change"
    },
    {
      "id": "spec-grounding-demonstrated",
      "description": "The AI tool's response cites specific node IDs and outcome IDs from the universe \u2014 the spec-as-contract approach is confirmed; the graph that the validator enforced is now the input that constrains machine reasoning",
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
      "id": "scene.ai-context-injected/o1",
      "outcome": "**The AI tool's response names specific node IDs from the universe** \u2014 not generic product architecture language, but the actual scene and object IDs from the spec."
    },
    {
      "id": "scene.ai-context-injected/o2",
      "outcome": "**The AI tool cites world_change outcome IDs when describing event flows** \u2014 `schema-conformant`, `references-resolved`, `semantic-graph-valid`, not \"the validation completes.\""
    },
    {
      "id": "scene.ai-context-injected/o3",
      "outcome": "**The response does not contradict any rule node's assertion** \u2014 the AI's recommendations must be consistent with `rule.determinism-boundary`, `rule.scene-as-fixture`, etc."
    },
    {
      "id": "scene.ai-context-injected/o4",
      "outcome": "**The AI tool distinguishes between active and stub nodes** \u2014 it does not describe `object.llm-authoring-layer` capabilities as present in the current product."
    }
  ],
  "connections": {
    "follows_from": [
      "scene.universe-serialized"
    ],
    "contrasts_with": [],
    "rules_in_effect": [
      "rule.determinism-boundary"
    ]
  }
}
```

# Scene: AI Context Injected

## Setup

The serialized universe JSON exists (`scene.universe-serialized` outcome `export-produced`). {{character.name}} is ready to use the spec as an AI tool input.

They open their AI tool of choice — Claude, in this context — and construct a system prompt that injects the universe JSON. The prompt instructs the model to ground all responses in the spec: to cite specific node IDs and outcome IDs when making claims, to reference the world_change chain when describing event flows, and to derive bounded context candidates from the object nodes rather than from general architectural knowledge.

## The Interaction

The universe JSON is injected. Depending on the AI tool, this may be:
- A system prompt containing the full JSON (works for universes under ~150KB)
- A user message with the JSON followed by the query (larger universes)
- A JSONL stream with specific node records injected as context (for targeted queries on large universes)

{{character.name}} asks the first query: "Based on the universe graph, what are the bounded context candidates for this product, and which world_change chains define the event flow between them?"

The AI tool responds. It does not describe the product in general terms. It names `object.nsm-validator`, `object.universe-graph`, and `object.serialized-universe` as the three primary capability boundaries. It traces the `follows_from` chain from `scene.node-authored` through `scene.pass1-passed`, `scene.pass2-passed`, `scene.pass3-passed`, and `scene.universe-fixture-passes` as the event flow within the validation bounded context. It cites the `world_change` outcomes at each step.

The response is grounded. It could only have been produced from this universe.

## Expected Outcomes

- **The AI tool's response names specific node IDs from the universe** — not generic product architecture language, but the actual scene and object IDs from the spec. `severity: blocking`
- **The AI tool cites world_change outcome IDs when describing event flows** — `schema-conformant`, `references-resolved`, `semantic-graph-valid`, not "the validation completes." `severity: blocking`
- **The response does not contradict any rule node's assertion** — the AI's recommendations must be consistent with `rule.determinism-boundary`, `rule.scene-as-fixture`, etc. `severity: warning`
- **The AI tool distinguishes between active and stub nodes** — it does not describe `object.llm-authoring-layer` capabilities as present in the current product. `severity: warning`

## When It Goes Wrong

**The AI tool produces generic architectural output.** The response describes "a validation service," "a graph database," and "a REST API" — none of which appear in the universe. The model is drawing on its training knowledge of similar products rather than the injected spec. {{character.name}} adds explicit instructions: "Do not describe any capability not present in the universe JSON. Cite the specific node ID for every claim you make."

**The universe JSON is too large for the context window.** The AI tool processes only the first half of the JSON, and the response is incomplete. {{character.name}} uses `--compact` to reduce whitespace and retries; or uses `--format jsonl` to extract specific node types and inject targeted subsets.

**The AI tool hallucinates an outcome ID.** The response references `world_change` outcome `validation-complete` — which does not exist in the universe. `validation-passed` is the correct outcome. {{character.name}} adds a citation check to the prompt: "After answering, list every outcome ID you cited and confirm it appears in the universe JSON."

## World Change

After this scene, the spec has been successfully used as an AI tool input. The model's response is grounded in the universe. `ai-context-ready` is produced.

## Connections

This scene follows from `scene.universe-serialized`.
