```json
{
  "id": "object.authoring-context",
  "type": "object",
  "version": "1.1",
  "status": "active",
  "owned_by": "story-complete-team",
  "outcomes": {
    "context-exported": "a {universe}.context.md (or .json) file exists containing the four authoring context sections sized for system prompt injection, written beside the universe directory rather than inside it — a file written into the directory is one the node loader would claim as a node",
    "character-state-known": "the authoring agent has the last known entry/exit emotional state for every character appearing in authored scenes",
    "world-state-known": "the authoring agent has the full set of satisfiable {source, outcome} pairs available as typed precondition sources — and only those, filtered by the same participation rule the validator applies, so nothing the export offers is something Pass 3 will then reject",
    "gaps-surfaced": "the authoring agent has identified stub nodes, scenes without world_change, prose preconditions, isolated stories, and orphaned scenes — every list computed over the participating subset, so a stub not yet placed in a story is not reported as a gap when that is a stub's normal state",
    "authoring-guide-generated": "a schema-derived authoring guide exists describing every node type's fields, prose skeleton, allowed values, connection semantics, and taxonomy, regenerated from the meta files rather than hand-maintained",
    "guide-drift-detected": "a guide that no longer matches the meta files it derives from fails the drift check rather than silently misinforming authors"
  },
  "exposes": ["context-exported", "gaps-surfaced", "authoring-guide-generated"],
  "depends_on": ["object.nsm-validator"],
  "tags": ["story-complete", "product-governance"],
  "connections": {
    "scenes": ["scene.authoring-context-exported", "scene.implementation-project-initialized"],
    "depends_on": ["object.nsm-validator"]
  }
}
```

# Object: The Authoring Context

## What This Does

The authoring context is the output of `tools/nsm_context.py export`. It is a structured document — `{universe}.context.md` or `{universe}.context.json` — containing the information an authoring agent (LLM) needs to continue extending a universe without hallucinating mismatched character states, unsatisfiable preconditions, or duplicate world-change IDs.

The document has four sections:

**1. Character State Continuity.** For each character, the complete ordered sequence of scenes they appear in, with entry (`character_state`) and exit (`character_state_after`) emotional states at each scene. The latest exit state tells the authoring agent where to continue the character's emotional arc.

**2. Satisfiable World State.** All `world_change` outcomes and named object `outcomes` declared by **participating** nodes. A typed precondition referencing any `{source, outcome}` pair on this list is satisfiable. The authoring agent uses this list to write preconditions that will pass Pass 3 without requiring additional scenes to be authored first.

**Participating — the validator's own predicate, not a local approximation.** This filter asked `status == "stub"` while `nsm/_participation.participates` excludes `stub`, `draft` **and** `deprecated`, and Pass 3 refuses to let a non-participating source satisfy a typed precondition. The export was therefore offering an authoring agent world state the merge gate would reject: seven such pairs in this very universe. The export and the validator have to answer *what exists* identically, or the export is instructions to write something that cannot merge. `_participation.py` exists because this rule had been transcribed by hand into twenty-eight places; this module was the twenty-ninth.

**3. Graph Gaps.** Five gap categories: unauthored nodes referenced by participating ones (foreshadowed or in a story's `scenes[]`); scenes without `world_change` (especially those needed as precondition sources); prose preconditions that could be formalized as `condition.` nodes; isolated stories with no ordering connections; and scenes not yet included in any story. Gap analysis tells the authoring agent where the graph is incomplete and what to author next.

Every list is computed over the same participating subset, for a reason the orphan list shows plainly: a stub scene that is not in any story is a stub doing exactly what a stub does, and reporting it as a gap puts a false item on a list the agent is told to act on. The "referenced but unauthored" list uses `is_unauthored` rather than the participation predicate, because those two questions differ — that list is a to-write list, and a retired node is not something anyone is waiting on.

**4. Schema Quick Reference.** Required and key optional fields per node type, in a compact table, read from `nsm/meta.schema.yaml` at run time rather than restated in code. The authoring agent uses this as an in-context reminder rather than having to read the schema separately.

## The Generated Authoring Guide

`tools/nsm_context.py guide` produces a second, universe-independent artifact: `docs/AUTHORING-GUIDE.generated.md`. Where the context export describes *one universe's current state*, the guide describes *the schema itself* — every node type's required and optional fields, the Pass 1 blocking and warning field sets, the prose skeleton (`required_narrative_sections`) each node type is expected to fill, every enum's allowed values, the connection type semantics, the story and scene taxonomy, and the integrity rules an author can violate. It is the field reference a spec repository ships to its authors.

The guide reports the prose skeleton as unenforced, because it is: no pass reads `required_narrative_sections`, and a node missing every section of it validates clean. That is a real gap in the engine, not in the guide, and the guide's job is to describe the schema as it actually behaves rather than as it reads. A field reference that implies a check nobody wrote is the same failure as a stale one — it tells an author something false with authority. Until the check exists, saying so is what keeps the guide honest.

It is generated, never hand-written. Every claim in it is read from `nsm/meta.schema.yaml`, `nsm/meta.connection-types.yaml`, or `nsm/meta.story-taxonomy.yaml` at generation time. This is what makes it trustworthy: a hand-maintained guide drifts from the schema silently, and a stale field reference is worse than none — it tells an author something false with authority.

The output is deterministic. There is no timestamp and no universe-specific content, so regenerating an unchanged schema produces a byte-identical file. That determinism is what makes the drift check possible: `guide --check` regenerates the guide, compares it to the committed copy, and exits non-zero when they differ. The check runs in CI (BR-G10). A schema version bump that does not regenerate the guide fails the build.

## What It Does Not Do

The authoring context does not replace validation. It is a pre-authoring tool, not a post-authoring check. The authoring agent uses it to start a session with context about where the universe stands; the NSM validator is run after authoring to confirm the new nodes are structurally correct.

The authoring context does not rank or prioritize gaps. It reports them; the authoring agent or the human author decides which gap to address next.

The context export is a generated artifact and is gitignored. It is regenerated at the start of each authoring session, not stored in version control. The markdown nodes are the source of truth. The generated authoring guide is the exception: it is committed, because a spec repository's authors must be able to read it without running the engine — and because a committed copy is what the drift check compares against.

## What It Depends On

The authoring context depends on `object.nsm-validator` having run recently enough that the gap analysis reflects the current universe state. On a universe with open Pass 2 blocking failures, some gap data may be unreliable (referenced nodes may not exist). The canonical workflow is: validate first, export context, then author new nodes.

## Connections

`object.authoring-context` is exercised in `scene.authoring-context-exported` and, when the export is handed on to a project that builds from the spec, in `scene.implementation-project-initialized`.
