```json
{
  "id": "condition.key-ally-identified",
  "type": "condition",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "tags": ["curse-of-strahd", "tarokka-outcome", "ally"],
  "assertion": "The party has consulted the Tarokka reading and knows who the fated ally is",
  "satisfied_by": ["scene.tarokka-reading"]
}
```

# Condition: Key Ally Identified

## What This State Means

The Tarokka reading has been conducted and the fated ally has been named. This condition becomes true after `scene.tarokka-reading` completes—the party now knows which NPC is destined to aid them in their struggle against Strahd.

## How It Is Reached

Madam Eva reads the Tarokka deck. The cards reveal which powerful figure in Barovia is fated to become the party's greatest ally. This is not prophecy of a future that might change—this is the revelation of an alignment that already exists, waiting to be discovered.

## What It Enables

Any subsequent scene involving seeking, meeting, or convincing the fated ally can reference this condition:

```json
{ "source": "scene.tarokka-reading", "outcome": "key-ally-identified" }
```

This ensures that the party has received guidance on who to seek before they begin their quest to gather allies.

## Significance

The Tarokka determines not just where the artifacts are, but also who will stand with the party. This ally will be crucial to success—chosen by fate itself.

## How It Is Broken

This condition is never invalidated. Once the Tarokka reading names the fated ally, that identification is permanent. No scene declares this condition in `violated_by`.

## Connections

Satisfied by: `scene.tarokka-reading`
