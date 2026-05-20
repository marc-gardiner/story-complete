```json
{
  "id": "story.delivery-export",
  "type": "story",
  "version": "1.0",
  "status": "active",
  "owned_by": "story-complete-team",
  "character": "character.engineering-lead",
  "story_type": "core-journey",
  "scenes": [
    "scene.gherkin-exported"
  ],
  "entry_conditions": [
    "export-produced: the universe has been serialized and universes/{name}/{name}.json exists and is current (scene.universe-serialized outcome)"
  ],
  "world_effects": [
    "a Gherkin test suite exists for the validated universe — one .feature file per active scene",
    "the spec's expected outcomes are executable assertions that a BDD test runner can evaluate without manual translation"
  ],
  "emotional_arc": [
    {
      "scene": "scene.gherkin-exported",
      "beat": "closure — the spec was authored, validated, reviewed, and exported; the Gherkin files are the moment it becomes executable; the engineering lead holds a test suite that enforces the product spec on every future code change"
    }
  ],
  "tags": ["story-complete", "product-governance", "phase-6"],
  "connections": {
    "follows_from": ["story.export-and-consume"],
    "contrasts_with": ["story.contradiction-resolution"]
  }
}
```

# Story: Delivery Export

## The Journey

The universe is validated and serialized. {{character.name}} (the engineering lead) is the primary character here — the consumer at the delivery boundary.

Phase 6 bridges the spec and the test runner. {{character.name}} runs the Gherkin export connector against the validated universe. Each scene in the universe — every carefully authored expected outcome, every setup condition, every precondition chain — becomes a `.feature` file with Given/When/Then clauses derived directly from the spec's structured fields.

The test suite is deterministic. The same validated universe always produces the same `.feature` files. A change to the universe that changes a scene's expected outcomes immediately changes the corresponding Then clause in the test suite. The spec and the test suite cannot drift: the connector closes the gap.

{{character.name}} reviews three representative files. She evaluates the Given clauses: are they specific enough to implement as test setup? She evaluates the Then clauses: are they specific enough to assert against in code? She verifies the file count: one `.feature` file per active scene, no stubs included.

The test suite is ready. It can be handed to a test engineer without further editing. The spec has become executable.

## How We Know It Worked

- One `.feature` file exists for each active (non-stub) scene in the universe
- Every `.feature` file is syntactically valid Gherkin parseable by standard BDD test runners
- Every Then clause corresponds to a listed expected outcome in the source scene — no outcomes invented, none omitted
- The engineering lead can identify at least one Given clause and one Then clause that a test engineer could implement as executable test code without asking for clarification

## Where It Can Go Wrong

The most significant failure mode is abstract precondition strings producing useless Given clauses. A scene whose preconditions say "character has completed onboarding" rather than citing a specific typed precondition produces a Given clause that a test engineer cannot implement. The fix is upstream: the scene's preconditions should be typed (`{ source, outcome }`) or specific enough to describe concrete setup state.

The second failure mode is using a stale serialized export. If the spec was updated after the last serialization run, the exported `.feature` files do not reflect the current spec. The engineering lead must confirm the export is current before handing the test suite to a test engineer. The canonical workflow: validate → serialize → export — in that order, in that session.

## Connections

This story follows from `story.export-and-consume` — the serialized universe must exist before the connector can run. It contrasts with `story.contradiction-resolution` — a universe with unresolved contradictions cannot produce a clean Gherkin export; contradictions must be resolved before delivery export is meaningful.
