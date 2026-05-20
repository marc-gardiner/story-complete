```json
{
  "id": "object.llm-authoring-layer",
  "type": "object",
  "version": "1.0",
  "status": "active",
  "owned_by": "story-complete-team",
  "outcomes": {
    "draft-produced": "a new node file exists with a schema-conformant JSON header and all required prose sections, generated from a natural-language description via module.llm-authoring",
    "schema-conformant": "the generated node draft passes Pass 1 without blocking failures — every required field is present and every value is from the allowed set",
    "brief-generated": "an architecture brief exists summarising bounded context candidates (from object nodes), primary event flows (from world_change chains), NFR contracts (from rule nodes), and dependency graph (from depends_on fields)"
  },
  "exposes": ["draft-produced", "brief-generated"],
  "depends_on": ["object.node-schema"],
  "tags": ["story-complete", "product-governance", "phase-4"],
  "connections": {
    "scenes": [
      "scene.node-drafted-with-ai",
      "scene.architecture-brief-generated"
    ],
    "rules": ["rule.determinism-boundary"],
    "depends_on": ["object.node-schema"]
  }
}
```

# Object: The LLM Authoring Layer

## What This Does

The LLM authoring layer is the Phase 4 AI-assisted authoring capability. It exposes two distinct modes of operation, both registered as bounded reasoning modules under `rule.determinism-boundary`.

**Mode 1 — Node Drafting (`module.llm-authoring`).** The spec-author describes the node they want to author in natural language: "I need a character for a mid-career professional returning to the job market after a five-year break." The layer reads the target node type's schema section from `object.node-schema`, constructs the required field list and allowed-value set, and produces a schema-conformant JSON header plus a populated prose scaffold for each required section. The draft is a starting point — structural scaffolding is done by the layer; specificity and narrative weight are done by the author.

**Mode 2 — Architecture Brief (`module.architecture-brief`).** The engineering lead provides the serialized universe JSON. The layer reads the object node IDs and their bounded-context prose, traces the `follows_from` chains and `world_change` outcomes to sketch event flows, reads the rule nodes as NFR contracts, and reads the `depends_on` fields to build a dependency graph. It produces a structured brief that the engineering lead can evaluate for architectural completeness without reading every node file individually.

Both modes cite specific node IDs in their output. Generic architecture language unsupported by node citations is a hallucination signal — the engineering lead is trained to ask for the source node ID for any claim in the brief.

## What It Does Not Do

The LLM authoring layer does not validate its own output. The spec-author must run the validator after receiving a node draft. The layer's best-effort schema conformance reduces Pass 1 failures, but structural correctness is not guaranteed.

The layer does not make design decisions. It does not choose between alternatives, resolve contradictions, or decide which preconditions are appropriate for a scene. Those decisions belong to the spec-author.

The layer does not generate final prose. The prose scaffold is placeholder-quality by design — correct structure, thin content. The spec-author rewrites every prose section before the node reaches `status: active`. A node whose prose is recognisably AI-generated scaffold is not ready for active status.

## What It Depends On

The LLM authoring layer depends on `object.node-schema` to guide generation. Without the schema, the layer cannot produce schema-conformant output. The dependency is consumed at generation time: the schema's field list for the target node type is injected into the module prompt.

## Connections

`object.llm-authoring-layer` is exercised in `scene.node-drafted-with-ai` (spec-author receives an AI-assisted node draft) and `scene.architecture-brief-generated` (engineering lead receives an AI-generated architecture brief). Both scenes are governed by `rule.determinism-boundary` — every LLM call is registered via `module.llm-authoring` or `module.architecture-brief` respectively.
