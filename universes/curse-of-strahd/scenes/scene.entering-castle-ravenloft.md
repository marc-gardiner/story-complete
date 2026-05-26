```json
{
  "id": "scene.entering-castle-ravenloft",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "primary_character": "character.adventuring-party",
  "location": "location.castle-ravenloft",
  "object": "object.strahd-dominion",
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
  ],
  "character_state": {
    "emotional": "scared",
    "expectation": "The party expects combat at the gate — to fight their way in, which is something they know how to do",
    "fear": "That the open gates are not an oversight but an invitation, and that being let in is more dangerous than being kept out"
  },
  "character_state_after": {
    "emotional": "overwhelmed",
    "shift": "Inside the castle, reality bends to Strahd's will — the party has entered a place where their skills matter less than his permission, and they feel the geometry of control closing around them"
  }
}
```

# Scene: Entering Castle Ravenloft

The party reaches the castle gates. They are open—Strahd invites them in. Combat against castle guardians, animated armor, or undead servants. The party penetrates the outer defenses and enters the castle proper. They feel Strahd's domain closing around them—magic becomes unpredictable, geometry shifts, the rules of reality bend to his will.
