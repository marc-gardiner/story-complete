```json
{
  "id": "condition.tome-location-known",
  "type": "condition",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "tags": ["curse-of-strahd", "tarokka-outcome", "artifact-location"],
  "produced_by": ["scene.tarokka-reading"],
  "precondition_format": "The party has consulted the Tarokka reading and knows where the Tome of Strahd rests"
}
```

# Condition: Tome Location Known

## What This State Means

The Tarokka reading has been conducted and the location of the Tome of Strahd has been revealed. This condition becomes true after `scene.tarokka-reading` completes—the location is now a fixed fact in the world, known to the party.

## How It's Produced

Madam Eva reads the Tarokka deck. The cards speak, revealing where Strahd's personal grimoire is hidden. Once the reading is complete, this knowledge becomes part of the world-state.

## What It Enables

Any subsequent scene requiring knowledge of the Tome's location can be gated by this condition as a typed precondition:

```json
{ "source": "scene.tarokka-reading", "outcome": "tome-location-known" }
```

This ensures the party must have the Tarokka reading before they can credibly seek the Tome.

## Significance

Of the three artifacts, Strahd most desperately guards the Tome. Knowing its location is dangerous knowledge—it will draw his attention directly.

## Connections

Produced by: `scene.tarokka-reading`
