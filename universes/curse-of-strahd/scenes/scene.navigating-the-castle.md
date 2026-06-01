```json
{
  "id": "scene.navigating-the-castle",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "primary_character": "character.adventuring-party",
  "location": "location.castle-ravenloft",
  "object": "object.castle-ravenloft-keys",
  "scene_type": "standard",
  "prominence": "major",
  "pass_threshold": 1.0,
  "preconditions": [
    {
      "source": "scene.entering-castle-ravenloft",
      "outcome": "castle-entered"
    }
  ],
  "world_change": [
    {
      "id": "strahd-engaged",
      "description": "The party has penetrated deep into the castle and is closing on Strahd's presence"
    }
  ],
  "tags": [
    "curse-of-strahd",
    "climax",
    "assault"
  ],
  "connections": {
    "follows_from": [
      "scene.entering-castle-ravenloft"
    ],
    "leads_to": [
      "scene.heart-of-sorrow-confrontation"
    ],
    "rules_in_effect": [
      "rule.strahd-dominion"
    ]
  },
  "character_state": {
    "emotional": "frightened",
    "expectation": "The party expects to navigate and fight their way through to Strahd \u2014 a terrible but comprehensible gauntlet",
    "fear": "That the castle is infinite, that Strahd can keep them trapped and attrited until nothing is left"
  },
  "character_state_after": {
    "emotional": "courageous",
    "shift": "Having survived the castle's malice \u2014 the shifting corridors, the impossible traps, the endless servants \u2014 the party arrives at Strahd carrying a grim clarity: they have passed every test except the last one"
  }
}
```

# Scene: Navigating the Castle

The party moves through Castle Ravenloft's halls. Strahd manipulates the castle itself against them—corridors shift, doorways vanish, traps appear. Combat against powerful servants. The castle is a living obstacle shaped by Strahd's will. The party must overcome not just enemies but the very architecture of the domain. Knowledge from the Tome helps guide them. Van Richten's experience proves invaluable.
