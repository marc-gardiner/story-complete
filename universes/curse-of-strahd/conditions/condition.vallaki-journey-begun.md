```json
{
  "id": "condition.vallaki-journey-begun",
  "type": "condition",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "tags": [
    "curse-of-strahd",
    "journey",
    "arrival-outcome"
  ],
  "assertion": "The party has departed the Village of Barovia and begun the journey northward toward Vallaki",
  "satisfied_by": [
    "scene.departure-to-vallaki"
  ]
}
```

# Condition: Vallaki Journey Begun

## What This State Means

The party has left the Village of Barovia behind and is travelling north toward Vallaki with Ireena. This condition becomes true after `scene.departure-to-vallaki` completes—the party is now on the road, committed to a direction.

## How It Is Reached

Having survived their first encounters in the Village of Barovia, the party chooses to escort Ireena toward the relative safety of Vallaki. The moment they set out, the journey is underway and this becomes part of the world-state.

## What It Enables

Scenes that can only occur once the party is on the road to Vallaki—most importantly encountering Madam Eva at the Tser Pool camp—reference this condition as a typed precondition:

```json
{ "source": "condition.vallaki-journey-begun", "outcome": "vallaki-journey-begun" }
```

This decouples the Tarokka-reading story from the precise scene chain of the arrival story while preserving the obligation that the party must be travelling before they can meet Madam Eva.

## How It Is Broken

This condition is never invalidated. Once the party departs the Village of Barovia for Vallaki the journey has begun; it cannot be un-begun. No scene declares this condition in `violated_by`.

## Connections

Satisfied by: `scene.departure-to-vallaki`
