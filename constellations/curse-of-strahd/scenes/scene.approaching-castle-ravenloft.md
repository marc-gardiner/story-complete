```json
{
  "id": "scene.approaching-castle-ravenloft",
  "type": "scene",
  "version": "1.0",
  "status": "draft",
  "owned_by": "curse-of-strahd",
  "primary_character": "character.returning-student",
  "secondary_characters": ["character.rudolph-van-richten", "character.ezmerelda-davenir"],
  "location": "location.castle-ravenloft",
  "object": "object.barovia-roads",
  "scene_type": "travel",
  "prominence": "major",
  "pass_threshold": 1.0,
  "tags": ["curse-of-strahd", "climax", "assault"],
  "world_change": [
    {
      "id": "castle-approach-begun",
      "description": "The party has begun their journey to Castle Ravenloft"
    }
  ],
  "preconditions": [
    { "source": "scene.artifacts-assembled", "outcome": "all-artifacts-held" }
  ],
  "connections": {
    "follows_from": ["scene.artifacts-assembled"],
    "leads_to": ["scene.entering-castle-ravenloft"],
    "rules_in_effect": ["rule.eternal-curse", "rule.darkness-eternal", "rule.servants-of-strahd"]
  }
}
```

# Scene: Approaching Castle Ravenloft

Journey through Barovia toward the castle. Strahd's servants attempt to stop the party. The landscape grows darker, colder. Castle Ravenloft looms in the distance, perched on its cliff, radiating malevolent power. The party feels Strahd's presence intensify as they draw near.
