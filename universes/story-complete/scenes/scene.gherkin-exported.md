```json
{
  "id": "scene.gherkin-exported",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "story-complete-team",
  "primary_character": "character.engineering-lead",
  "location": "location.serialized-output",
  "object": "object.execution-connectors",
  "scene_type": [
    "threshold",
    "happy-path",
    "resolution"
  ],
  "pass_threshold": 0.85,
  "prominence": "moderate",
  "preconditions": [
    "export-produced: the universe has been serialized and universes/{name}/{name}.json exists and is current (scene.universe-serialized outcome)"
  ],
  "character_state": {
    "emotional": "powerful",
    "expectation": "The Gherkin export will produce readable, test-runnable .feature files that a test engineer can execute without additional translation \u2014 the scene is the test, the connector makes it runnable",
    "fear": "The Given/When/Then mapping will be too mechanical to be useful \u2014 precondition strings that are too abstract to set up, interaction summaries that are too vague to implement as test steps"
  },
  "character_state_after": {
    "emotional": "satisfied",
    "shift": "The spec-to-test translation is complete and deterministic \u2014 the .feature files can be handed to a test engineer without further editing; the spec's expected outcomes are now executable assertions that will fail when the product drifts from the spec"
  },
  "world_change": [
    {
      "id": "gherkin-exported",
      "description": "A .feature file exists for each active scene in the validated universe, with Given/When/Then clauses mapped from preconditions/interaction/expected-outcomes respectively",
      "outcome_type": "signal"
    },
    {
      "id": "test-suite-ready",
      "description": "The exported .feature files are syntactically valid Gherkin and can be executed by a standard BDD test runner without modification",
      "outcome_type": "verification"
    },
    {
      "id": "delivery-bridge-confirmed",
      "description": "The engineering lead has verified that the Given and Then clauses in at least one .feature file are specific enough to implement as executable test code without requesting clarification from the spec-author",
      "outcome_type": "explanation"
    }
  ],
  "tags": [
    "story-complete",
    "product-governance",
    "phase-6"
  ],
  "expected_outcomes": [
    {
      "id": "scene.gherkin-exported/o1",
      "outcome": "**One .feature file exists for each active, non-stub scene in the universe** \u2014 stubs are excluded; only active scenes produce Gherkin output."
    },
    {
      "id": "scene.gherkin-exported/o2",
      "outcome": "**Each .feature file is syntactically valid Gherkin** \u2014 parseable by Cucumber, Behave, and SpecFlow without modification."
    },
    {
      "id": "scene.gherkin-exported/o3",
      "outcome": "**Every Then clause corresponds directly to a listed expected outcome in the source scene** \u2014 no outcomes are invented, no outcomes are omitted."
    },
    {
      "id": "scene.gherkin-exported/o4",
      "outcome": "**The Given clauses are specific enough to identify what setup is required** \u2014 \"Given the universe has been serialized\" is sufficient; \"Given some prior steps have been completed\" is not."
    }
  ],
  "connections": {
    "follows_from": [
      "scene.universe-serialized"
    ],
    "contrasts_with": [],
    "rules_in_effect": [
      "rule.determinism-boundary"
    ]
  }
}
```

# Scene: Gherkin Exported

## Setup

The universe has been serialized (`scene.universe-serialized` outcome `export-produced`). The validated JSON export exists at `universes/{name}/{name}.json` and is current — serialized after the most recent validation pass. {{character.name}} is running `execution-connectors gherkin-export --universe {name}` from `location.serialized-output`.

The export directory is empty or contains a prior export run that is about to be overwritten. The connector will produce one `.feature` file per scene node in the universe.

## The Interaction

The Gherkin connector reads the serialized universe JSON. For each scene node, it constructs a `.feature` file using the scene's structured fields:

**Given** — derived from `preconditions[]`. Each precondition string becomes a Given clause. Typed preconditions (`{ source, outcome }`) are resolved to their prose description from the source node's `world_change[].description`. The result is a set of human-readable setup conditions: "Given the spec-author has reviewed the schema for the target node type."

**When** — derived from the scene's `## The Interaction` section heading plus the scene ID. A short summary of the interaction is extracted from the first sentence of the interaction prose. The When clause names the action: "When the spec-author authors a new node file."

**Then** — derived from `## Expected Outcomes`. Each outcome bullet becomes a Then clause. The `severity: blocking` outcomes are marked as critical scenarios; `severity: warning` outcomes become tagged as warnings. "Then the node file has all required fields populated with valid values."

The connector writes the `.feature` file to `gherkin/{universe}/scene.{name}.feature`. It logs the mapping: scene ID → feature file path, precondition count → Given clause count, outcome count → Then clause count.

{{character.name}} opens the output directory and reviews three representative files: a threshold scene, a standard scene, and the adversarial scene `scene.contradiction-flagged`. She evaluates whether the Given clauses are specific enough to implement as test setup, whether the Then clauses are specific enough to assert against, and whether the Gherkin is syntactically valid.

## Expected Outcomes

- **One .feature file exists for each active, non-stub scene in the universe** — stubs are excluded; only active scenes produce Gherkin output. `severity: blocking`
- **Each .feature file is syntactically valid Gherkin** — parseable by Cucumber, Behave, and SpecFlow without modification. `severity: blocking`
- **Every Then clause corresponds directly to a listed expected outcome in the source scene** — no outcomes are invented, no outcomes are omitted. `severity: blocking`
- **The Given clauses are specific enough to identify what setup is required** — "Given the universe has been serialized" is sufficient; "Given some prior steps have been completed" is not. `severity: warning`

## When It Goes Wrong

**A scene's precondition string is too abstract for a Given clause.** The scene has a precondition: "character has completed previous work." The connector cannot resolve this to a specific setup condition — it is not a typed precondition and its prose is not specific. The Given clause reads "Given character has completed previous work." A test engineer cannot implement this setup. The fix is in the source scene: the precondition should be replaced with a typed precondition or a specific inline string.

**A scene with an empty `preconditions[]` produces an entry-less feature.** The threshold scene for the universe has no preconditions (it is the entry point). The connector produces a `.feature` file with no Given clauses — just a When and Then. This is valid Gherkin: a scenario with no Given clauses is a valid scenario. The connector does not fail; it produces a simpler test specification.

**A Then clause from a verbose expected outcome is too long.** The outcome "The spec-author can identify at least one specific, actionable next step without scrolling past the fold of the rendered page" produces a Then clause that is 23 words long. Long Then clauses are valid Gherkin but harder to match in test implementation. The connector truncates at 80 characters with a note: full outcome text in the feature file comment.

## World Change

After this scene, `object.execution-connectors` has produced a Gherkin test suite from the validated spec. `gherkin-exported` is produced: `.feature` files exist for all active scenes. `test-suite-ready` is produced: the files are syntactically valid and ready for BDD execution. The spec is now also a test specification — the same graph that the validator enforces is now runnable as a test suite.

## Connections

This scene follows from `scene.universe-serialized`. It contrasts with `scene.contradiction-flagged` — the adversarial counterpart where spec incoherence prevents a clean export.
