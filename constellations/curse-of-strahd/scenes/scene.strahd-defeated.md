```json
{
  "id": "scene.strahd-defeated",
  "type": "scene",
  "version": "1.0",
  "status": "draft",
  "owned_by": "curse-of-strahd",
  "primary_character": "character.returning-student",
  "secondary_characters": ["character.strahd-von-zarovich", "character.ireena-kolyana"],
  "location": "location.castle-ravenloft",
  "object": "object.sunsword",
  "scene_type": "victory",
  "prominence": "major",
  "pass_threshold": 1.0,
  "tags": ["curse-of-strahd", "climax", "victory"],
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
  "preconditions": [
    { "source": "scene.confronting-strahd", "outcome": "strahd-defeated" }
  ],
  "connections": {
    "follows_from": ["scene.confronting-strahd"],
    "contrasts_with": ["scene.party-consumed-by-darkness"],
    "rules_in_effect": []
  }
}
```

# Scene: Strahd Defeated (Victory Ending)

Strahd falls. The Sunsword pierces his heart. His magic unravels. The ancient vampire, who ruled for centuries and believed himself immortal, is destroyed. The Tome's knowledge and the holy symbol's power were instrumental in his downfall. With his death, the curse binding Barovia shatters. The eternal darkness lifts. Sunlight breaks through the clouds for the first time in a hundred years. The mist clears. People weep. Barovia is free.
