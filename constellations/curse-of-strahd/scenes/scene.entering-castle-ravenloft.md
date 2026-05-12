```json
{
  "id": "scene.entering-castle-ravenloft",
  "type": "scene",
  "version": "1.0",
  "status": "draft",
  "owned_by": "curse-of-strahd",
  "primary_character": "character.adventuring-party",
  "location": "location.castle-ravenloft",
  "object": "object.castle-entrance",
  "scene_type": "standard",
  "prominence": "major",
  "pass_threshold": 1.0,
  "preconditions": [
    {
      "source": "scene.approaching-castle-ravenloft",
      "outcome": "castle-approach-begun"
    }
  ],
  "world_change": [
    {
      "id": "castle-entered",
      "description": "The party has breached the castle's outer defenses and entered Castle Ravenloft proper"
    }
  ],
  "tags": [
    "curse-of-strahd",
    "climax",
    "assault"
  ],
  "connections": {
    "follows_from": [
      "scene.approaching-castle-ravenloft"
    ],
    "leads_to": [
      "scene.navigating-the-castle"
    ],
    "rules_in_effect": [
      "rule.strahd-dominion"
    ]
  },
  "secondary_characters": [
    "character.rudolph-van-richten"
  ]
}
```

# Scene: Entering Castle Ravenloft

The party reaches the castle gates. They are open—Strahd invites them in. Combat against castle guardians, animated armor, or undead servants. The party penetrates the outer defenses and enters the castle proper. They feel Strahd's domain closing around them—magic becomes unpredictable, geometry shifts, the rules of reality bend to his will.
