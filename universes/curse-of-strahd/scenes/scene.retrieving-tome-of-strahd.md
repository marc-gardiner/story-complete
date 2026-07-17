```json
{
  "id": "scene.retrieving-tome-of-strahd",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "primary_character": "character.adventuring-party",
  "location": "location.barovia-realm",
  "object": "object.tome-of-strahd",
  "scene_type": "standard",
  "prominence": "major",
  "pass_threshold": 1.0,
  "preconditions": [
    {
      "source": "condition.tome-location-known",
      "outcome": "tome-location-known"
    }
  ],
  "world_change": [
    {
      "id": "tome-acquired",
      "description": "The party has located and obtained the Tome of Strahd and learned his true weaknesses"
    }
  ],
  "tags": [
    "curse-of-strahd",
    "artifacts",
    "tome"
  ],
  "expected_outcomes": [
    {
      "id": "scene.retrieving-tome-of-strahd/o1",
      "outcome": "The party has obtained the Tome of Strahd and read crucial passages"
    },
    {
      "id": "scene.retrieving-tome-of-strahd/o2",
      "outcome": "The party now understands Strahd's weaknesses and vulnerabilities"
    },
    {
      "id": "scene.retrieving-tome-of-strahd/o3",
      "outcome": "The party has accessed Strahd's most intimate possessions and he will be enraged"
    }
  ],
  "connections": {
    "follows_from": [
      "scene.tarokka-reading"
    ],
    "leads_to": [
      "scene.artifacts-assembled"
    ],
    "rules_in_effect": []
  },
  "character_state": {
    "emotional": "anxious",
    "expectation": "The party expects the Tome to be the most dangerous retrieval — Strahd's most personal possession, most heavily guarded",
    "fear": "That reading Strahd's private history will reveal something that makes him harder to hate, or that the knowledge within will show them how unlikely their victory truly is"
  },
  "character_state_after": {
    "emotional": "anguished",
    "shift": "The Tome's contents are a wound — to know Strahd's history, his grief, and the nature of his corruption is to hold knowledge that complicates the simplicity of killing him, even as it equips them to do so"
  }
}
```

# Scene: Retrieving the Tome of Strahd

## Setup

The party travels to where the Tome of Strahd is hidden. This location is likely to be deeply guarded—perhaps within Castle Ravenloft itself, or in a hidden archive protected by Strahd's magic. The Tome is Strahd's most personal possession. It contains his journal, his secrets, his fears, and his true history. Strahd does not guard it lightly.

## The Interaction

Obtaining the Tome is the most difficult of the three artifacts to retrieve. It may require infiltration, negotiation, or direct confrontation with Strahd's most powerful servants. The location itself may be a puzzle or challenge to navigate.

When the Tome is opened and read, the party learns Strahd's true weaknesses—not just tactically, but spiritually and magically. They learn his real name, the source of his power, and the nature of the curse that binds him. This knowledge is power.

## Expected Outcomes

- **Severity: blocking** — The party has obtained the Tome of Strahd and read crucial passages
- **Severity: blocking** — The party now understands Strahd's weaknesses and vulnerabilities
- **Severity: warning** — The party has accessed Strahd's most intimate possessions and he will be enraged

## When It Goes Wrong

If the Tome is damaged or lost, the party loses critical tactical knowledge. If the party is caught reading it while Strahd is aware, he will move to destroy them immediately.

## World Change

All three artifacts are now within reach. The party has the knowledge they need to confront Strahd. The final step—assembling the artifacts and bringing them into battle—awaits.

## Connections

Follows from: `scene.interpreting-the-reading`

Leads to: `scene.artifacts-assembled` (once all three are obtained)
