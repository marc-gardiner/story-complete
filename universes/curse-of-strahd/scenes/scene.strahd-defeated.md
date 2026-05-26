```json
{
  "id": "scene.strahd-defeated",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "primary_character": "character.adventuring-party",
  "location": "location.castle-ravenloft",
  "object": "object.sunsword",
  "scene_type": ["resolution", "happy-path"],
  "prominence": "major",
  "pass_threshold": 1.0,
  "preconditions": [
    {
      "source": "scene.confronting-strahd",
      "outcome": "strahd-defeated"
    }
  ],
  "world_change": [
    {
      "id": "strahd-destroyed",
      "description": "Strahd von Zarovich has been defeated and destroyed"
    },
    {
      "id": "curse-broken",
      "description": "The curse binding Barovia and Strahd has been shattered"
    },
    {
      "id": "barovia-freed",
      "description": "Barovia and its people are released from Strahd's dominion and the eternal darkness"
    }
  ],
  "tags": [
    "curse-of-strahd",
    "climax",
    "victory"
  ],
  "connections": {
    "follows_from": [
      "scene.confronting-strahd"
    ],
    "contrasts_with": [
      "scene.party-consumed-by-darkness"
    ],
    "rules_in_effect": []
  },
  "secondary_characters": [
    "character.strahd-von-zarovich",
    "character.ireena-kolyana"
  ],
  "character_state": {
    "emotional": "overwhelmed",
    "expectation": "The party has committed everything to this moment — the expectation is survival, not triumph, as the battle reaches its climax",
    "fear": "That Strahd will not fall, that even the Sunsword is not enough, that they will die here and the curse will deepen"
  },
  "character_state_after": {
    "emotional": "peaceful",
    "shift": "When the sunlight breaks through for the first time in a century, the party does not feel triumph — they feel the ache of everything it cost and the profound quiet of a world that has exhaled a breath it has been holding for generations"
  }
}
```

# Scene: Strahd Defeated (Victory Ending)

Strahd falls. The Sunsword pierces his heart. His magic unravels. The ancient vampire, who ruled for centuries and believed himself immortal, is destroyed. The Tome's knowledge and the holy symbol's power were instrumental in his downfall. With his death, the curse binding Barovia shatters. The eternal darkness lifts. Sunlight breaks through the clouds for the first time in a hundred years. The mist clears. People weep. Barovia is free.
