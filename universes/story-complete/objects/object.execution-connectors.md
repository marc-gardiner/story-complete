```json
{
  "id": "object.execution-connectors",
  "type": "object",
  "version": "1.0",
  "status": "active",
  "owned_by": "story-complete-team",
  "outcomes": {
    "gherkin-exported": "a .feature file exists for each scene in the validated universe, with Given/When/Then clauses mapped from preconditions/interaction/expected-outcomes respectively",
    "jira-synced": "each story node in the universe has a corresponding Jira issue with title, description, and acceptance criteria populated from the story's world_effects and scene expected outcomes",
    "workflow-triggered": "a GitHub Actions workflow has been triggered by a universe validation event — a PR gate that blocks merge on validator failures"
  },
  "exposes": ["gherkin-exported", "jira-synced"],
  "depends_on": ["object.serialized-universe"],
  "tags": ["story-complete", "product-governance", "phase-6"],
  "connections": {
    "scenes": [
      "scene.gherkin-exported"
    ],
    "depends_on": ["object.serialized-universe"]
  }
}
```

# Object: The Execution Connectors

## What This Does

The execution connectors are the Phase 6 delivery bridge. They consume the serialized universe JSON and produce artefacts that engineering teams use to plan, test, and ship work — without requiring the delivery tooling to understand the Story Complete format. The connectors are the last mile between the spec and execution.

**Gherkin export.** Each scene node in the validated universe becomes a `.feature` file. The mapping is deterministic: `preconditions[]` becomes Given clauses, the scene interaction prose is summarised as a When clause, and each `expected_outcomes` entry becomes a Then clause. The exported `.feature` files are syntactically valid Gherkin and can be executed by standard BDD test runners (Cucumber, Behave, SpecFlow) without modification. The scene is the fixture; the `.feature` file is the fixture format the test runner expects.

**Jira sync (bidirectional).** Each story node becomes a Jira issue. Story ID becomes the issue key suffix. Story `world_effects` become the acceptance criteria. Story `scenes[]` become sub-tasks or linked issues. Changes to the Jira issue description or acceptance criteria are propagated back to the story node on the next sync cycle — the universe is the source of truth, but the Jira board reflects it in real time.

**GitHub Actions workflow.** The connector provides a reusable workflow step that runs `nsm/validate.py` as a PR gate. Any PR touching the `universes/` directory triggers the full validation pipeline. Blocking failures (`block` severity) fail the PR check. Warnings are reported as annotations but do not block merge.

## What It Does Not Do

The execution connectors do not generate code. They generate spec-derivative artefacts — test specifications, issue descriptions, CI gates — that serve the engineering workflow. Code generation is not a Story Complete capability.

The connectors do not make the spec-to-Jira sync bidirectional for design decisions. Only content fields (descriptions, acceptance criteria) are synced. Structural changes — story decomposition, scene ordering, precondition chains — are made in the Story Complete universe, not in Jira.

The connectors do not replace the serializer. They consume `object.serialized-universe` output. The serializer must run successfully before any connector can operate.

## What It Depends On

The execution connectors depend on `object.serialized-universe` — specifically, a current validated export. A connector run against a stale or unvalidated export may produce artefacts that do not reflect the current spec. The canonical workflow is: validate → serialize → connect.

## Connections

`object.execution-connectors` is exercised in `scene.gherkin-exported`, where the engineering lead exports the validated universe as a runnable Gherkin test suite. The Gherkin export demonstrates the connector's core value proposition: the spec-as-test, no manual translation.
