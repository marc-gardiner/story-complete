```json
{
  "id": "story.marionette-conformance",
  "type": "story",
  "version": "1.0",
  "status": "active",
  "owned_by": "story-complete-team",
  "character": "character.engineering-lead",
  "story_type": "core-journey",
  "scenes": [
    "scene.test-suite-generated",
    "scene.conformance-gap-detected",
    "scene.conformance-report-produced"
  ],
  "entry_conditions": [
    "the universe passes all validation passes and the serialized export is current",
    "an implementation generated from the spec exists, with a test surface the extractor can collect from"
  ],
  "world_effects": [
    "a conformance report exists proving, per scene and per blocking outcome, whether the implementation matches the spec",
    "immutable eval_result nodes exist in the universe, hash-anchored to the spec state each run proved against"
  ],
  "tags": ["story-complete", "product-governance", "marionette"],
  "connections": {
    "follows_from": ["story.export-and-consume"]
  }
}
```

# Story: Marionette Conformance

## The Journey

Everything before this story is spec-side: the universe is authored, validated, and serialized. This story is where the architecture pays out — where the graph stops being a description and becomes an enforcement mechanism against a real implementation.

{{character.name}} starts by generating the test suite *from the graph*. No authoring: the scenes are the fixtures, so stubs, assertions with stable outcome IDs, adversarial cases, NFR checks, and pass thresholds are all reads from material that already exists. Then the harness's "complete" implementation meets the deterministic layers, and one blocking outcome turns out to have no covering assertion — the spine-override failure mode, caught as set arithmetic rather than noticed in staging. The violation returns to the harness as a templated, falsifiable instruction; the corrected suite clears every deterministic layer; the report is produced; and immutable, hash-anchored eval_result nodes are written back into the universe.

The arc of the story is a trust inversion. {{character.name}} begins skeptical of a self-reported implementation and ends holding proof that required no trust at all: extraction instead of self-description, set membership instead of judgment, a template instead of an LLM's phrasing, and a hash that expires the proof automatically when the spec moves.

## How We Know It Worked

- The generated suite's traceability is complete: every active scene, every blocking outcome ID, mapped before any test runs
- The gap the harness's own summary hid was caught by a deterministic layer and blocked the run
- The correction round-tripped through the templated instruction without human translation
- The final report distinguishes proved from unknown, and its eval_result records carry the outcome-block hashes that make staleness computable

## Where It Can Go Wrong

The dangerous failure is not a red report — red reports are the system working. The dangerous failures are the quiet ones: a manifest accepted as a self-report (rejected at Layer 0), a semantic LLM finding promoted to blocking severity (forbidden — deterministic findings block, semantic findings warn), or a green report surviving a spec edit it no longer describes (killed by the hash). Each guard exists because the corresponding quiet failure was the status quo this product was built against.

## Connections

This story follows from `story.export-and-consume` — the serialized universe is Marionette's spec-side input, so conformance checking begins where export ends. It has no outgoing story edges yet; the Architecture and UI Marionette arms will follow from it when they are authored.
