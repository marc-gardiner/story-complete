```json
{
  "id": "object.serialized-universe",
  "type": "object",
  "version": "1.0",
  "status": "active",
  "owned_by": "story-complete-team",
  "outcomes": {
    "export-produced": "a single {universe}.json file exists containing all node headers, full prose, parsed sections, and explicit edge list",
    "ai-context-ready": "the serialized JSON has been injected into an AI tool's context window and the tool has acknowledged the universe structure",
    "summary-ready": "prose sections have been extracted from the serialized JSON and assembled into a stakeholder-readable narrative summary"
  },
  "exposes": ["export-produced", "summary-ready"],
  "depends_on": ["object.nsm-validator"],
  "tags": ["story-complete", "product-governance"],
  "connections": {
    "scenes": [
      "scene.universe-serialized",
      "scene.ai-context-injected",
      "scene.summary-extracted",
      "scene.narrative-reviewed"
    ],
    "depends_on": ["object.nsm-validator"]
  }
}
```

# Object: The Serialized Universe

## What This Does

The serialized universe is the output of `tools/serialize.py`. It is a single JSON file — `universes/{name}/{name}.json` — containing the complete universe in a structure optimized for machine consumption: all node headers (the structured JSON), all prose (unsectioned and section-parsed), and an explicit edge list built from every `connections` block and structural shorthand field in the universe.

The serialized universe is the artifact that bridges the authoring surface and every downstream consumer. An AI tool cannot efficiently parse 40 markdown files. It can efficiently process a 200KB JSON with a consistent schema. The architecture brief generator, the UI design brief generator, and the Gherkin exporter all consume the serialized universe as their input.

Typed preconditions are exported with the thing they point at inlined, so a consumer does not have to chase the reference: a scene source resolves to its `world_change` entry, an object source to its named outcome, and a condition source to the condition's `assertion` (a condition produces one world state and has no outcomes to look up). A precondition the serializer cannot resolve carries `resolved: null` rather than being dropped.

The serializer is deterministic. Given the same universe directory, it always produces the same output (modulo `generated_at` timestamp). No LLM calls are made during serialization. Template variables (double-brace scope.field syntax) are optionally resolved with `--resolve-templates`. Output can be compacted with `--compact` or streamed as JSONL with `--format jsonl`.

## What It Does Not Do

The serialized universe does not validate. Serialization happens after validation passes. If the universe has not passed validation, the serialized output may contain references to nodes that do not exist or outcomes that are not satisfiable. The serializer trusts the validator has run.

The serialized universe does not generate downstream artifacts directly. It is the input to generation tools — the architecture brief generator, the UI brief generator, the Gherkin exporter. These tools are separate (`object.execution-connectors` for Jira/Gherkin, Phase 4 module for briefs).

The serialized universe is a generated artifact and is gitignored. It is regenerated on demand, not stored in version control. The markdown files are the source of truth.

## What It Depends On

The serialized universe depends on `object.nsm-validator` having produced a passing result before serialization runs. An unvalidated universe can be serialized, but the output is untrusted. The canonical workflow is: validate first, serialize after.

## Connections

`object.serialized-universe` is exercised in `scene.universe-serialized`, `scene.ai-context-injected`, `scene.summary-extracted`, and `scene.narrative-reviewed`.
