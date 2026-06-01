```json
{
  "id": "scene.confronting-strahd",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "primary_character": "character.adventuring-party",
  "location": "location.castle-ravenloft",
  "object": "object.sunsword",
  "scene_type": "standard",
  "prominence": "major",
  "pass_threshold": 1.0,
  "preconditions": [
    {
      "source": "scene.heart-of-sorrow-confrontation",
      "outcome": "heart-of-sorrow-destroyed"
    }
  ],
  "world_change": [
    {
      "id": "strahd-defeated",
      "description": "Strahd von Zarovich has been defeated in direct combat and destroyed"
    },
    {
      "id": "party-defeated",
      "description": "The party has been overwhelmed and destroyed by Strahd von Zarovich"
    },
    {
      "id": "strahd-redeemed",
      "description": "Strahd has been touched by love or sacrifice and chosen redemption"
    }
  ],
  "tags": [
    "curse-of-strahd",
    "climax",
    "final-battle"
  ],
  "connections": {
    "follows_from": [
      "scene.heart-of-sorrow-confrontation"
    ],
    "leads_to": [
      "scene.strahd-defeated",
      "scene.party-consumed-by-darkness",
      "scene.strahd-redeemed"
    ],
    "contrasts_with": [
      "scene.strahd-defeated",
      "scene.party-consumed-by-darkness",
      "scene.strahd-redeemed"
    ],
    "rules_in_effect": [
      "rule.strahd-dominion"
    ]
  },
  "secondary_characters": [
    "character.strahd-von-zarovich",
    "character.ireena-kolyana"
  ],
  "character_state": {
    "emotional": "courageous",
    "expectation": "The party expects everything they have done to be enough — that preparation, sacrifice, and will are the variables that determine this outcome",
    "fear": "That Strahd is simply too powerful, that centuries of existence and mastery over his domain cannot be overcome no matter what they carry"
  },
  "character_state_after": {
    "emotional": "overcome",
    "shift": "The battle does not resolve into clarity — every party member carries the knowledge that they stood in that moment and were tested against something older and stranger than they are, and the outcome has changed them regardless of which direction it fell"
  }
}
```

# Scene: Confronting Strahd

Face-to-face with Strahd von Zarovich. The final battle. Strahd is powerful—vampire lord, wizard, master of his own domain. But the party holds three artifacts, has knowledge of his weaknesses, and brings allies. The battle is titanic. Magic clashes against divine power. The Sunsword burns with golden light. The holy symbol channels divine wrath. The Tome's revelations enable tactical advantage.

The outcome is uncertain. Any of three endings is possible. This scene does not resolve—it branches.
