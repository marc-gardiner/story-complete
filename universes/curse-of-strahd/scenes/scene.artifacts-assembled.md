```json
{
  "id": "scene.artifacts-assembled",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "primary_character": "character.adventuring-party",
  "location": "location.barovia-realm",
  "object": "object.artifact-trinity",
  "scene_type": ["resolution", "happy-path"],
  "prominence": "major",
  "pass_threshold": 1.0,
  "preconditions": [
    {
      "source": "scene.locating-holy-symbol",
      "outcome": "holy-symbol-acquired"
    },
    {
      "source": "scene.retrieving-sunsword",
      "outcome": "sunsword-acquired"
    },
    {
      "source": "scene.retrieving-tome-of-strahd",
      "outcome": "tome-acquired"
    }
  ],
  "world_change": [
    {
      "id": "all-artifacts-held",
      "description": "The party now holds all three artifacts: the holy symbol, the Sunsword, and the Tome of Strahd"
    },
    {
      "id": "party-ready-for-final-battle",
      "description": "The party is now fully prepared to confront Strahd with all the means necessary for victory"
    }
  ],
  "tags": [
    "curse-of-strahd",
    "artifacts",
    "milestone"
  ],
  "expected_outcomes": [
    {
      "id": "scene.artifacts-assembled/o1",
      "outcome": "The party confirms they hold all three artifacts"
    },
    {
      "id": "scene.artifacts-assembled/o2",
      "outcome": "The party is now ready to face Strahd directly"
    },
    {
      "id": "scene.artifacts-assembled/o3",
      "outcome": "The party feels the weight of what is coming and the knowledge that many have tried this path before and failed"
    }
  ],
  "connections": {
    "follows_from": [
      "scene.locating-holy-symbol",
      "scene.retrieving-sunsword",
      "scene.retrieving-tome-of-strahd"
    ],
    "leads_to": [
      "story.assault-on-castle-ravenloft"
    ],
    "rules_in_effect": []
  },
  "character_state": {
    "emotional": "proud",
    "expectation": "The party expects this moment to feel triumphant — the culmination of weeks of sacrifice finally held in their hands",
    "fear": "That the weight of what must come next will crush the satisfaction — that holding the tools of victory does not guarantee it"
  },
  "character_state_after": {
    "emotional": "courageous",
    "shift": "The party has run out of reasons to delay — holding all three artifacts, they face the truth that they have become the people this moment requires, or they have not, and there is only one way to find out"
  }
}
```

# Scene: Artifacts Assembled

## Setup

The party has gathered all three artifacts. Whether they meet in a safe location, at Van Richten's hideout, or elsewhere, they pause to assess their progress. They hold in their possession three legendary items—the holy symbol, the Sunsword radiating golden light, and the Tome containing Strahd's secrets. The weight of what they have accomplished settles upon them.

## The Interaction

This is a moment of preparation and reflection. The party may study the Tome further, practice with the Sunsword, or perform rituals with the holy symbol. They may also receive counsel from Van Richten and Ezmerelda about the final confrontation. There is a sense of finality and inevitability: the time for gathering and preparing is over. The only road left is the road to Castle Ravenloft.

## Expected Outcomes

- **Severity: blocking** — The party confirms they hold all three artifacts
- **Severity: blocking** — The party is now ready to face Strahd directly
- **Severity: warning** — The party feels the weight of what is coming and the knowledge that many have tried this path before and failed

## When It Goes Wrong

If the party loses an artifact at this stage, they must decide whether to retrieve it or attempt the final battle without it. Proceeding without all three artifacts significantly increases the difficulty and risk.

## World Change

The quest for artifacts is complete. The party is no longer in preparation mode—they are ready. All preconditions for the final assault are now satisfied. The party can now march toward Castle Ravenloft with the means to end the curse.

The story `story.assault-on-castle-ravenloft` is now fully unlocked and accessible.

## Connections

Follows from: All three artifact acquisition scenes

Leads to: `story.assault-on-castle-ravenloft` (the final confrontation can now begin)
