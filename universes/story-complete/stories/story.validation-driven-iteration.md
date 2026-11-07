```json
{
  "id": "story.validation-driven-iteration",
  "type": "story",
  "version": "1.0",
  "status": "active",
  "owned_by": "story-complete-team",
  "character": "character.spec-author",
  "story_type": "core-journey",
  "scenes": [
    "scene.pass2-passed",
    "scene.pass3-passed",
    "scene.telemetry-validated",
    "scene.universe-fixture-passes"
  ],
  "entry_conditions": [
    "at least one node exists in the universe directory with schema-conformant status"
  ],
  "world_effects": [
    "the universe passes Pass 2 (all references resolve)",
    "the universe passes Pass 3 (semantic graph is valid, preconditions are satisfiable, coverage checks pass)",
    "the universe passes Pass 4 (all universe fixture assertions hold)"
  ],
  "emotional_arc": [
    {
      "scene": "scene.pass2-passed",
      "beat": "connection — the graph is not a collection of files but a connected structure; every reference resolves; the universe has topology"
    },
    {
      "scene": "scene.pass3-passed",
      "beat": "reckoning — the semantic graph is either coherent or it reveals a design gap; warnings are the validator being honest about real decisions the spec-author has made"
    },
    {
      "scene": "scene.telemetry-validated",
      "beat": "accountability — a coherent spec is not enough; the validator confirms the blocking outcomes are bound to registered telemetry, so the running product can be measured against what was promised"
    },
    {
      "scene": "scene.universe-fixture-passes",
      "beat": "authority — the domain invariants hold; the spec is not just valid, it is correct by the universe's own declared standards"
    }
  ],
  "tags": ["story-complete", "product-governance"],
  "decision_log": [
    "SPIDR soft signal, P and R (2026-11-07, SPIDR gate spec 2.0): kept as one story. After Pass 3 the author goes on to telemetry validation or to the universe fixtures; each branch is one scene, and both are part of reaching a fully valid universe (see world_effects). R: scene.pass3-passed runs the validator's own governance rules at once by design; it is the scene that checks them.",
    "follows_from story.spec-authoring: a state dependency, not a sequencing preference. Validation needs at least one schema-conformant node in the universe directory (entry condition), which is what spec authoring produces."
  ],
  "connections": {
    "follows_from": ["story.spec-authoring"],
    "leads_to": ["story.export-and-consume"],
    "contrasts_with": ["story.contradiction-resolution"]
  }
}
```

# Story: Validation-Driven Iteration

## The Journey

{{character.name}} has passed Pass 1 and has a structurally conformant universe. The deeper validation now begins. Pass 2 checks that every reference resolves — every connection ID points to a real node, every typed precondition names a real outcome. Pass 3 checks that the universe makes sense as a graph: preconditions are satisfiable, coverage is adequate, quality gates fire where they should.

Pass 3 almost never produces a clean pass on the first run. Not because the spec-author made mistakes but because Pass 3 surfaces things that are genuinely ambiguous at the authoring stage: a precondition that seemed satisfiable but whose satisfying scene is in a different story than the one containing this scene; an object with no adversarial coverage; a story that triggers an INVEST criterion the spec-author did not consider.

The iteration loop is the intended experience. {{character.name}} runs the validator. They read each warning and failure. They make decisions: correct the spec, or acknowledge the warning as a deliberate design choice. They re-run. The universe converges toward clean.

Pass 4 is the final check: the universe's own declared domain invariants, expressed as assertions in the `universe.` node. These are the assertions the spec-author authored themselves. If they fail, either the spec has drifted from the invariants or the assertions were authored incorrectly. Either way, the spec-author is the one who resolves it.

The story ends with all three passes clean — or with deliberate, documented warnings that the spec-author accepts.

## How We Know It Worked

- The universe passes Pass 2 with no blocking failures
- The universe passes Pass 3 — or all Pass 3 warnings are acknowledged as deliberate design choices
- The universe passes Pass 4 — all universe fixture assertions hold
- The spec-author can explain any warning the validator produces: is it a design choice or a spec gap?

## Where It Can Go Wrong

The most significant failure mode is an orphaned precondition: a scene that requires a world state that no story produces. This is not a typo — it is a spec gap. The scene references a world state that the author assumed existed but never authored. The fix is either authoring the missing scene or restructuring the precondition chain. Both take time.

The second failure mode is a SPIDR hard block: a story that triggers three sizing dimensions simultaneously. This requires splitting the story, which requires rethinking scene boundaries and precondition chains. It is the validator correctly identifying that the spec-author has put too many things in one story.

## Connections

This story follows from `story.spec-authoring` (schema conformance established) and leads to `story.export-and-consume` (universe is ready to export). It contrasts with `story.contradiction-resolution` — both are validator-driven, but one resolves graph coherence and the other resolves a design conflict.
