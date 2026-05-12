```json
{
  "id": "condition.holy-symbol-location-known",
  "type": "condition",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "tags": ["curse-of-strahd", "tarokka-outcome", "artifact-location"],
  "produced_by": ["scene.tarokka-reading"],
  "precondition_format": "The party has consulted the Tarokka reading and knows where the holy symbol of Ravenloft rests"
}
```

# Condition: Holy Symbol Location Known

## What This State Means

The Tarokka reading has been conducted and the location of the holy symbol has been revealed. This condition becomes true after `scene.tarokka-reading` completes—the location is now a fixed fact in the world, known to the party.

## How It's Produced

Madam Eva reads the Tarokka deck. The cards speak, revealing where the holy symbol may be found. Once spoken, this knowledge becomes part of the world-state.

## What It Enables

Any subsequent scene that requires knowledge of the holy symbol's location can be gated by this condition as a typed precondition:

```json
{ "source": "scene.tarokka-reading", "outcome": "holy-symbol-location-known" }
```

This ensures the party must have the Tarokka reading before they can credibly seek the artifact.

## Connections

Produced by: `scene.tarokka-reading`
