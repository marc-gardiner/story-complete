```json
{
  "id": "condition.sunsword-location-known",
  "type": "condition",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "tags": ["curse-of-strahd", "tarokka-outcome", "artifact-location"],
  "produced_by": ["scene.tarokka-reading"],
  "precondition_format": "The party has consulted the Tarokka reading and knows where the Sunsword rests"
}
```

# Condition: Sunsword Location Known

## What This State Means

The Tarokka reading has been conducted and the location of the Sunsword has been revealed. This condition becomes true after `scene.tarokka-reading` completes—the location is now a fixed fact in the world, known to the party.

## How It's Produced

Madam Eva reads the Tarokka deck. The cards speak, revealing where the legendary Sunsword may be found. Once the reading is complete, this knowledge becomes part of the world-state.

## What It Enables

Any subsequent scene requiring knowledge of the Sunsword's location can be gated by this condition as a typed precondition:

```json
{ "source": "scene.tarokka-reading", "outcome": "sunsword-location-known" }
```

This ensures the party must have the Tarokka reading before they can credibly seek the Sunsword.

## Connections

Produced by: `scene.tarokka-reading`
