```json
{
  "id": "story.export-and-consume",
  "type": "story",
  "version": "1.0",
  "status": "active",
  "owned_by": "story-complete-team",
  "character": "character.spec-author",
  "story_type": "core-journey",
  "scenes": [
    "scene.universe-serialized",
    "scene.ai-context-injected"
  ],
  "entry_conditions": [
    "universe passes all validation passes (Pass 1, Pass 2, Pass 3, Pass 3L2)"
  ],
  "world_effects": [
    "universes/{name}/{name}.json exists and is current",
    "the spec has been used as AI tool input and produced grounded, universe-specific output"
  ],
  "tags": ["story-complete", "product-governance"],
  "connections": {
    "follows_from": ["story.validation-driven-iteration"],
    "leads_to": ["story.stakeholder-handoff"],
    "runs_parallel_to": ["story.stakeholder-handoff"]
  }
}
```

# Story: Export and Consume

## The Journey

The universe is validated. The spec is coherent — structurally, referentially, semantically, and by its own domain invariants. Now {{character.name}} transforms it from a collection of markdown files into a machine-consumable artifact.

`python tools/serialize.py --universe {name}` runs. Every node file is parsed. Every JSON header is extracted. Every prose section is split into a dictionary keyed by heading. Every edge is built from every connections block, every structural shorthand field, every typed precondition source. The output is a single JSON file.

{{character.name}} then uses the JSON as an AI tool input. They inject it into Claude's context and ask: what are the bounded context candidates, what are the primary event flows, and what do the rule nodes imply for the architecture? The response names specific node IDs, specific outcome IDs, specific rule assertions. It could not have been produced without the universe in context.

This is the demonstration that the spec-as-contract approach works: the AI tool is constrained by the same graph that the validator enforced. The spec is not just valid — it is useful.

## How We Know It Worked

- The JSON file is produced and is valid JSON
- The AI tool's response cites specific node IDs from the universe rather than generic architecture language
- The response distinguishes active capabilities from stub capabilities (Phase 4-6)
- Running the serializer again on the same validated universe produces the same output

## Where It Can Go Wrong

The primary failure mode is an AI response that is generic despite having the universe in context. The model falls back on training knowledge rather than the injected spec. Mitigation is prompt engineering: explicit instructions to cite specific node IDs for every claim, followed by a self-check step where the model confirms each cited ID exists in the universe JSON.

The secondary failure mode is universe size. A very large universe exceeds the effective context window. Use `--compact` to reduce whitespace, or `--format jsonl` to stream specific node records.

## Connections

This story follows from `story.validation-driven-iteration` and leads to `story.stakeholder-handoff`. The export-and-consume and stakeholder-handoff stories run partially in parallel — the AI consumption and the stakeholder review use the same serialized artifact.
