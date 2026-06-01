```json
{
  "id": "condition.heart-of-sorrow-destroyed",
  "type": "condition",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "tags": ["curse-of-strahd", "castle-ravenloft", "strahd-mechanic", "assault-precondition"],
  "assertion": "The Heart of Sorrow has been destroyed; Strahd is now vulnerable to permanent defeat inside Castle Ravenloft",
  "satisfied_by": ["scene.heart-of-sorrow-confrontation"],
  "violated_by": []
}
```

# Condition: Heart of Sorrow Destroyed

## What This State Means

The giant crystal heart in Castle Ravenloft (area K20) has been destroyed. Strahd can no longer absorb damage through it. He is now vulnerable to being reduced to 0 HP inside his own castle and permanently defeated.

## How It Is Reached

The party physically destroys the Heart of Sorrow at area K20 within Castle Ravenloft. The Heart has 50 HP and resets each dawn, so the party must reach it and destroy it during a single castle assault phase.

## What It Enables

Any scene in the final confrontation with Strahd that resolves in his permanent defeat is gated on this condition — or on the party having drawn Strahd outside the castle's grounds, which bypasses the Heart's protection entirely.

## How It Is Broken

This condition is never invalidated. Once the Heart of Sorrow is physically destroyed it cannot regenerate. It does not reset at dawn after destruction.

## Connections

Object that produces this condition when destroyed: `object.heart-of-sorrow`
