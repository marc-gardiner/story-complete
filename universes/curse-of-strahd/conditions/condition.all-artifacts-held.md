```json
{
  "id": "condition.all-artifacts-held",
  "type": "condition",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "tags": [
    "curse-of-strahd",
    "artifact",
    "assault-precondition"
  ],
  "assertion": "The party holds all three Tarokka-named artifacts: the holy symbol of Ravenloft, the Sunsword, and the Tome of Strahd",
  "satisfied_by": [
    "scene.artifacts-assembled"
  ],
  "violated_by": [
    "scene.artifact-lost-to-strahd"
  ]
}
```

# Condition: All Artifacts Held

## What This State Means

The party has gathered all three artifacts named by the Tarokka reading: the holy symbol of Ravenloft, the Sunsword, and the Tome of Strahd. This condition becomes true after `scene.artifacts-assembled` completes—the party is now materially prepared for the assault on Castle Ravenloft.

## How It Is Reached

Each artifact is recovered in its own scene; `scene.artifacts-assembled` is the convergence point where the party confirms it holds all three together. Once assembled, the world-state records that the party is armed for the final confrontation.

## What It Enables

Scenes in the assault on Castle Ravenloft that require the party to be fully equipped reference this condition as a typed precondition:

```json
{ "source": "condition.all-artifacts-held", "outcome": "all-artifacts-held" }
```

This keeps the assault story flat: it gates on the world-state "all artifacts held" rather than reaching across the collect-the-artifacts scene chain, avoiding cross-story path proliferation while preserving NSM integrity.

## How It Is Broken

This condition is broken if the party loses an artifact before the final confrontation. `scene.artifact-lost-to-strahd` produces `artifact-taken-by-strahd` — Strahd claims one of the three, and the party no longer holds all artifacts.

## Connections

Satisfied by: `scene.artifacts-assembled`

Violated by: `scene.artifact-lost-to-strahd`
