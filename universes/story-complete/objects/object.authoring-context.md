```json
{
  "id": "object.authoring-context",
  "type": "object",
  "version": "1.0",
  "status": "active",
  "owned_by": "story-complete-team",
  "outcomes": {
    "context-exported": "a {universe}.context.md (or .json) file exists containing the four authoring context sections sized for system prompt injection",
    "character-state-known": "the authoring agent has the last known entry/exit emotional state for every character appearing in authored scenes",
    "world-state-known": "the authoring agent has the full set of satisfiable {source, outcome} pairs available as typed precondition sources",
    "gaps-surfaced": "the authoring agent has identified stub nodes, scenes without world_change, prose preconditions, isolated stories, and orphaned scenes"
  },
  "exposes": ["context-exported", "gaps-surfaced"],
  "depends_on": ["object.nsm-validator"],
  "tags": ["story-complete", "product-governance"],
  "connections": {
    "scenes": ["scene.authoring-context-exported"],
    "depends_on": ["object.nsm-validator"]
  }
}
```

# Object: The Authoring Context

## What This Does

The authoring context is the output of `tools/nsm_context.py export`. It is a structured document — `{universe}.context.md` or `{universe}.context.json` — containing the information an authoring agent (LLM) needs to continue extending a universe without hallucinating mismatched character states, unsatisfiable preconditions, or duplicate world-change IDs.

The document has four sections:

**1. Character State Continuity.** For each character, the complete ordered sequence of scenes they appear in, with entry (`character_state`) and exit (`character_state_after`) emotional states at each scene. The latest exit state tells the authoring agent where to continue the character's emotional arc.

**2. Satisfiable World State.** All `world_change` outcomes (from non-stub scenes) and named `outcomes` (from object nodes) currently declared in the universe. A typed precondition referencing any `{source, outcome}` pair on this list is satisfiable. The authoring agent uses this list to write preconditions that will pass Pass 3 without requiring additional scenes to be authored first.

**3. Graph Gaps.** Five gap categories: stub nodes referenced by active nodes (foreshadowed or in draft story scenes[]); scenes without `world_change` (especially those needed as precondition sources); prose preconditions that could be formalized as `condition.` nodes; isolated stories with no ordering connections; and scenes not yet included in any story. Gap analysis tells the authoring agent where the graph is incomplete and what to author next.

**4. Schema Quick Reference.** Required and key optional fields per node type, in a compact table. The authoring agent uses this as an in-context reminder rather than having to read `nsm/meta.schema.yaml` separately.

## What It Does Not Do

The authoring context does not replace validation. It is a pre-authoring tool, not a post-authoring check. The authoring agent uses it to start a session with context about where the universe stands; the NSM validator is run after authoring to confirm the new nodes are structurally correct.

The authoring context does not rank or prioritize gaps. It reports them; the authoring agent or the human author decides which gap to address next.

The authoring context is a generated artifact and is gitignored. It is regenerated at the start of each authoring session, not stored in version control. The markdown nodes are the source of truth.

## What It Depends On

The authoring context depends on `object.nsm-validator` having run recently enough that the gap analysis reflects the current universe state. On a universe with open Pass 2 blocking failures, some gap data may be unreliable (referenced nodes may not exist). The canonical workflow is: validate first, export context, then author new nodes.

## Connections

`object.authoring-context` is exercised in `scene.authoring-context-exported`.
