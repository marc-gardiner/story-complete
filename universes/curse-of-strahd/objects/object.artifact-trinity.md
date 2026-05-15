```json
{
  "id": "object.artifact-trinity",
  "type": "object",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "tags": ["curse-of-strahd", "artifacts", "victory-requirement"],
  "outcomes": {
    "all-artifacts-held": "The party possesses all three artifacts: the holy symbol, the Sunsword, and the Tome of Strahd",
    "party-ready-for-final-battle": "The party is fully prepared to confront Strahd with all necessary means"
  },
  "connections": {
    "scenes": [
      "scene.locating-holy-symbol",
      "scene.retrieving-sunsword",
      "scene.retrieving-tome-of-strahd",
      "scene.artifacts-assembled"
    ],
    "rules": []
  }
}
```

# Object: The Artifact Trinity

## What It Is

The unified collection of three legendary artifacts: the holy symbol of Ravenloft, the Sunsword, and the Tome of Strahd. Together, they represent the complete means to confront and defeat Strahd von Zarovich.

## What It Represents

- Faith (the holy symbol)
- Physical power (the Sunsword)
- Knowledge (the Tome)

Together, they are balanced: faith alone is insufficient; might alone is insufficient; knowledge alone is insufficient. Only all three together provide the means to victory.

## How It's Used

The party gathers the three artifacts across three separate quests. Once assembled, the trinity becomes the critical resource for the final assault on Castle Ravenloft.

## Why It Matters

The Tarokka reading reveals where these artifacts are. Their acquisition is the entire middle act of the campaign. They are non-negotiable for victory—without them, defeating Strahd is nearly impossible.

## Connections

Scenes that exercise it:
- `scene.locating-holy-symbol`
- `scene.retrieving-sunsword`
- `scene.retrieving-tome-of-strahd`
- `scene.artifacts-assembled`
