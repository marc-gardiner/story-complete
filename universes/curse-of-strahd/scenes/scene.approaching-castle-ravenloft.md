```json
{
  "id": "scene.approaching-castle-ravenloft",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "primary_character": "character.adventuring-party",
  "location": "location.castle-ravenloft",
  "object": "object.barovia-roads",
  "scene_type": "threshold",
  "prominence": "major",
  "pass_threshold": 1.0,
  "preconditions": [
    {
      "source": "condition.all-artifacts-held",
      "outcome": "all-artifacts-held"
    }
  ],
  "world_change": [
    {
      "id": "castle-approach-begun",
      "description": "The party has begun their journey to Castle Ravenloft"
    }
  ],
  "tags": [
    "curse-of-strahd",
    "climax",
    "assault"
  ],
  "connections": {
    "follows_from": [
      "scene.artifacts-assembled"
    ],
    "leads_to": [
      "scene.entering-castle-ravenloft"
    ],
    "rules_in_effect": [
      "rule.eternal-curse",
      "rule.darkness-eternal",
      "rule.servants-of-strahd"
    ]
  },
  "secondary_characters": [
    "character.rudolph-van-richten",
    "character.ezmerelda-davenir"
  ],
  "character_state": {
    "emotional": "courageous",
    "expectation": "The party expects the road to the castle to be the last test before the test that matters — difficult but navigable with what they now carry",
    "fear": "That no preparation is ever truly enough, that the castle's looming presence is Strahd already winning before they arrive"
  },
  "character_state_after": {
    "emotional": "frightened",
    "shift": "The castle does not need to say anything — its presence alone communicates that Strahd has been waiting, that this is his arena, and that every step taken toward those gates is taken on his terms"
  }
}
```

# Scene: Approaching Castle Ravenloft

Journey through Barovia toward the castle. Strahd's servants attempt to stop the party. The landscape grows darker, colder. Castle Ravenloft looms in the distance, perched on its cliff, radiating malevolent power. The party feels Strahd's presence intensify as they draw near.
