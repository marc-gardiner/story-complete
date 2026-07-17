```json
{
  "id": "scene.retrieving-sunsword",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "primary_character": "character.adventuring-party",
  "location": "location.barovia-realm",
  "object": "object.sunsword",
  "scene_type": "standard",
  "prominence": "major",
  "pass_threshold": 1.0,
  "preconditions": [
    {
      "source": "condition.sunsword-location-known",
      "outcome": "sunsword-location-known"
    }
  ],
  "world_change": [
    {
      "id": "sunsword-acquired",
      "description": "The party has located and obtained the legendary Sunsword"
    }
  ],
  "tags": [
    "curse-of-strahd",
    "artifacts",
    "sunsword"
  ],
  "expected_outcomes": [
    {
      "id": "scene.retrieving-sunsword/o1",
      "outcome": "The party has obtained the Sunsword"
    },
    {
      "id": "scene.retrieving-sunsword/o2",
      "outcome": "The party has drawn Strahd's direct attention through claiming his most-feared weapon"
    },
    {
      "id": "scene.retrieving-sunsword/o3",
      "outcome": "The party understands that obtaining the artifacts is not hidden work—Strahd knows they are coming for him now"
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
    "emotional": "hopeful",
    "expectation": "The party expects a powerful artifact in a guarded place — a worthy challenge with a worthy prize at the end",
    "fear": "That the Sunsword's awakening will alert Strahd and bring consequences they are not yet ready to face"
  },
  "character_state_after": {
    "emotional": "exposed",
    "shift": "When the Sunsword ignites, the party feels both powerful and visible — they have declared themselves openly to Strahd, and the relief of holding the light does not erase the dread of what it has announced"
  }
}
```

# Scene: Retrieving the Sunsword

## Setup

The party travels to the location of the Sunsword as revealed by the Tarokka. This location may be a dragon's hoard, a wizard's tower, a noble's vault, or another location guarded by powerful forces. The Sunsword is no ordinary blade—it is legendary, guarded, and actively resisted by those who serve darkness.

## The Interaction

The scene is likely to be a combat encounter or a series of challenges. The Sunsword is not easily taken. Strahd's servants may be guarding it, or it may be trapped by magic. The party must fight or outwit the defenders and claim the blade.

When the Sunsword is drawn, it radiates light—brilliant, golden, and warm. In the darkness of Barovia, this light is almost blinding and undeniably powerful. Strahd, wherever he is, feels the Sunsword's awakening.

## Expected Outcomes

- **Severity: blocking** — The party has obtained the Sunsword
- **Severity: blocking** — The party has drawn Strahd's direct attention through claiming his most-feared weapon
- **Severity: warning** — The party understands that obtaining the artifacts is not hidden work—Strahd knows they are coming for him now

## When It Goes Wrong

If the party is defeated in obtaining the Sunsword, they will lose the blade or lose a party member. Strahd may take the Sunsword for himself as a trophy, requiring the party to recover it later.

## World Change

Two-thirds of the necessary artifacts have been obtained. The party has also announced themselves clearly to Strahd. Stealth is no longer possible. The final act is approaching.

## Connections

Follows from: `scene.interpreting-the-reading`

Leads to: `scene.artifacts-assembled`
