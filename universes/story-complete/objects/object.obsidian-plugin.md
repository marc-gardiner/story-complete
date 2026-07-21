```json
{
  "id": "object.obsidian-plugin",
  "type": "object",
  "version": "1.1",
  "status": "deprecated",
  "owned_by": "story-complete-team",
  "outcomes": {
    "template-inserted": "a new node file has been created from the Obsidian command palette with all required sections and a valid JSON header pre-populated for the selected node type",
    "validation-displayed": "Pass 1-3 results are displayed inline in the Obsidian editor — node IDs and field paths are shown for each issue without requiring a terminal context switch",
    "graph-rendered": "the universe graph is rendered in Obsidian's graph view with connection type labels and node type colouring, making the edge structure visible alongside the markdown source",
    "ai-assist-invoked": "the LLM authoring assistant has been invoked from within the Obsidian editor to produce a schema-conformant node draft from the spec-author's natural-language description"
  },
  "exposes": ["template-inserted", "validation-displayed", "graph-rendered"],
  "depends_on": ["object.nsm-validator"],
  "tags": ["story-complete", "product-governance", "phase-5"],
  "connections": {
    "scenes": [
      "scene.spec-validated-in-obsidian"
    ],
    "rules": ["rule.determinism-boundary"],
    "depends_on": ["object.nsm-validator"]
  }
}
```

# Object: The Obsidian Plugin — deprecated

## Why This Is Deprecated

**Deprecated 2026-07-21.** The roadmap retired the Obsidian plugin on the grounds that users already have authoring tools and building another one is the wrong bet. This node went on declaring `status: active` for weeks after that decision — the self-model asserting a live capability the product had killed, which is the drift the required sequence exists to catch.

The *role* this object was specced for is real and still wanted: close the gap between authoring and validation for someone who does not live in a terminal. Only the vehicle changed. `object.cowork-authoring-surface` carries that role now, and inherits the two outcomes that survive the change — inline validation feedback, and node creation from a description rather than from JSON.

Two outcomes do not survive. `graph-rendered` was a bet on Obsidian's own graph view; `tools/visualize.py` covers that ground and does not need an editor to do it. `ai-assist-invoked` belonged to `object.llm-authoring-layer` all along and was only ever surfaced here.

The node is kept rather than deleted because it records a decision. What follows is what it declared when it was live.

## What This Did

The Obsidian plugin is the primary distribution channel for Story Complete in Phase 5. It surfaces all four surfaces of the product — schema guidance, validation feedback, graph navigation, and AI-assisted authoring — inside the Obsidian markdown editor, eliminating the context switch between authoring and validation.

**Node template authoring.** The command palette command `Story Complete: New node` prompts the spec-author to select a node type and displays the required fields. The plugin inserts a pre-populated JSON header and required prose section stubs directly into a new file, named correctly per convention. The spec-author never writes a JSON header from scratch.

**Inline Pass 1-3 validation.** The plugin runs the validation pipeline on every file save (configurable; default: on save). Pass 1, 2, and 3 results are surfaced as editor decorations — broken references are highlighted in the connections block, missing required fields are flagged inline, and INVEST/SPIDR signals appear as a sidebar panel. The spec-author sees the validator's output without opening a terminal.

**Graph view.** The Obsidian graph view is extended with node type colouring (character nodes are distinct from scene nodes, etc.) and connection type labels (`follows_from`, `leads_to`, `contradicts`, `foreshadows`). The spec-author can see the shape of their universe graph while navigating the markdown files.

**LLM authoring assistant (Phase 5 Wave 3).** The `object.llm-authoring-layer` is accessible from the Obsidian command palette once connected to the author's API key. The spec-author invokes it inline, enters a natural-language node description, and receives a draft in the editor without switching to a separate tool.

## What It Does Not Do

The plugin does not replace the command-line validator. The terminal `nsm/validate.py` remains the canonical validation tool for CI/CD pipelines, pre-PR gates, and full-universe reporting. The plugin surfaces validation feedback for the file currently being edited; the full pipeline report requires the CLI.

The plugin does not store universe state. Every validation run reads the current files fresh. There is no persistent graph index in the plugin — the same determinism property as the CLI.

The plugin does not author prose for the spec-author. Template stubs are scaffolding only. The quality bar for active status requires human-written prose.

## What It Depends On

The Obsidian plugin depends on `object.nsm-validator` — it runs the same validation passes as the CLI, embedded as a plugin dependency. The validator's determinism property is preserved: inline validation uses the same logic as the pipeline.

## Connections

`object.obsidian-plugin` is exercised in `scene.spec-validated-in-obsidian`, where the spec-author experiences the compressed authoring-validation feedback loop within the Obsidian editor. The plugin is governed by `rule.determinism-boundary` — its embedded validation passes are deterministic; the LLM authoring assistant invocations are registered modules.
