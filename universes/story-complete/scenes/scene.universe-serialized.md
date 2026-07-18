```json
{
  "id": "scene.universe-serialized",
  "type": "scene",
  "version": "1.1",
  "status": "active",
  "owned_by": "story-complete-team",
  "primary_character": "character.spec-author",
  "location": "location.serialized-output",
  "object": "object.serialized-universe",
  "scene_type": "threshold",
  "pass_threshold": 0.9,
  "prominence": "major",
  "preconditions": [
    "the universe has passed all four validation passes including Pass 4 universe assertions (scene.universe-fixture-passes outcome: universe-assertions-satisfied)"
  ],
  "character_state": {
    "emotional": "confident",
    "expectation": "The serializer will produce a complete JSON file with all nodes and edges",
    "fear": "The serialized file will be too large or too unstructured for the AI tool to parse effectively"
  },
  "character_state_after": {
    "emotional": "proud",
    "shift": "The spec now exists in a form that machines can process as efficiently as humans can read it; the boundary between authoring and consumption has been crossed"
  },
  "world_change": [
    {
      "id": "export-produced",
      "description": "universes/{name}/{name}.json exists: a single file containing all node headers, full prose, parsed section dictionaries, and an explicit edge list derived from all connections blocks",
      "outcome_type": "state-change"
    },
    {
      "id": "export-format-explained",
      "description": "The serializer's output structure is documented: nodes array with id/type/status/header/prose/sections, edges array with source/target/type; the format is stable and reproducible \u2014 the same validated universe always produces the same JSON",
      "outcome_type": "explanation"
    }
  ],
  "tags": [
    "story-complete",
    "product-governance",
    "happy-path"
  ],
  "expected_outcomes": [
    {
      "id": "scene.universe-serialized/o1",
      "outcome": "**The JSON file is valid and parseable** \u2014 `json.loads()` succeeds; all fields are present."
    },
    {
      "id": "scene.universe-serialized/o2",
      "outcome": "**Every node in the universe directory appears in the `nodes` array** \u2014 no nodes are silently omitted."
    },
    {
      "id": "scene.universe-serialized/o3",
      "outcome": "**Every edge is represented** \u2014 the edge list includes all connections block entries, all shorthand structural fields, and all typed precondition sources."
    },
    {
      "id": "scene.universe-serialized/o4",
      "outcome": "**The `sections` dictionary for each node contains the prose sections keyed by normalised heading** \u2014 a scene node's sections dict has `setup`, `the_interaction`, `expected_outcomes`, `when_it_goes_wrong`, `world_change`, `connections`."
    },
    {
      "id": "scene.universe-serialized/o5",
      "outcome": "**The serializer is deterministic** \u2014 running it twice on the same input produces the same output (excluding `generated_at`)."
    }
  ],
  "connections": {
    "follows_from": [
      "scene.universe-fixture-passes"
    ],
    "leads_to": [
      "scene.ai-context-injected",
      "scene.summary-extracted",
      "scene.test-suite-generated"
    ],
    "rules_in_effect": [
      "rule.determinism-boundary"
    ]
  }
}
```

# Scene: Universe Serialized

## Setup

The universe has passed all four validation passes (`scene.universe-fixture-passes` outcome `universe-assertions-satisfied`). {{character.name}} is now ready to export the universe to the machine-readable format.

They run `python tools/serialize.py --universe {name}`. The command reads every `.md` file in the universe directory, parses each JSON header and prose section, builds the explicit edge list from all connections blocks and structural shorthand fields, and writes a single JSON file.

## The Interaction

The serializer runs. It imports `_node_io.load_nodes()` to parse the markdown files — the same parser the validator uses. It extracts the JSON header from each file and the full prose text after the closing code fence. It parses the prose into sections (one key per `## Heading`, normalised to lowercase with underscores).

It builds the edge list using the same edge extraction logic as `tools/visualize.py`: shorthand structural fields (`primary_character`, `location`, `object`), `connections` block entries, `preconditions[].source` references, and `produced_by` entries. Each edge is `{ source, target, type }`. Duplicate edges are deduplicated.

The JSON is written to `universes/{name}/{name}.json`:

```json
{
  "universe": { "name": "...", "genre": "product-spec", "node_count": 32, "edge_count": 124, ... },
  "nodes": [ { "id": "...", "type": "...", "status": "...", "header": {...}, "prose": "...", "sections": {...} }, ... ],
  "edges": [ { "source": "...", "target": "...", "type": "..." }, ... ]
}
```

The terminal reports: `story-complete: 32 nodes, 124 edges -> universes/story-complete/story-complete.json (240.5 KB)`.

The file is gitignored — it is a derived artifact, not source. It is regenerated on demand.

## Expected Outcomes

- **The JSON file is valid and parseable** — `json.loads()` succeeds; all fields are present. `severity: blocking`
- **Every node in the universe directory appears in the `nodes` array** — no nodes are silently omitted. `severity: blocking`
- **Every edge is represented** — the edge list includes all connections block entries, all shorthand structural fields, and all typed precondition sources. `severity: blocking`
- **The `sections` dictionary for each node contains the prose sections keyed by normalised heading** — a scene node's sections dict has `setup`, `the_interaction`, `expected_outcomes`, `when_it_goes_wrong`, `world_change`, `connections`. `severity: warning`
- **The serializer is deterministic** — running it twice on the same input produces the same output (excluding `generated_at`). `severity: blocking`

## When It Goes Wrong

**A node with an invalid JSON header silently fails.** If a node file has a malformed JSON header (should have been caught by Pass 1), the serializer's `parse_node()` returns `None` and the node is omitted from the output with no error. {{character.name}} runs the validator before serializing — this case should not occur on a validated universe.

**The JSON file is too large to inject into a context window.** A very large universe (Curse of Strahd at 344KB) may exceed the effective context window of some AI tools when injected as a single document. Mitigation: use `--compact` to reduce whitespace, or filter to a subset of nodes using `--format jsonl` and inject specific node lines rather than the full file.

## World Change

After this scene, `universes/{name}/{name}.json` exists. `export-produced` is produced. The universe is available for AI consumption and downstream processing.

## Connections

This scene follows from `scene.universe-fixture-passes`. It leads to `scene.ai-context-injected`, `scene.summary-extracted`, and `scene.test-suite-generated` — the serialized universe is the spec-side input to every Continuity conformance run.
