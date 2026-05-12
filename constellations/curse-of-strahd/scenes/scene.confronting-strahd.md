```json
{
  "id": "scene.confronting-strahd",
  "type": "scene",
  "version": "1.0",
  "status": "draft",
  "owned_by": "curse-of-strahd",
  "primary_character": "character.adventuring-party",
  "location": "location.castle-ravenloft",
  "object": "object.sunsword",
  "scene_type": "standard",
  "prominence": "major",
  "pass_threshold": 1.0,
  "preconditions": [
    {
      "source": "scene.navigating-the-castle",
      "outcome": "strahd-engaged"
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
      "scene.navigating-the-castle"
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
  ]
}
```

# Scene: Confronting Strahd

Face-to-face with Strahd von Zarovich. The final battle. Strahd is powerful—vampire lord, wizard, master of his own domain. But the party holds three artifacts, has knowledge of his weaknesses, and brings allies. The battle is titanic. Magic clashes against divine power. The Sunsword burns with golden light. The holy symbol channels divine wrath. The Tome's revelations enable tactical advantage.

The outcome is uncertain. Any of three endings is possible. This scene does not resolve—it branches.
