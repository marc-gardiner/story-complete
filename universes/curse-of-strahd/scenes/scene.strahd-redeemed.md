```json
{
  "id": "scene.strahd-redeemed",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "primary_character": "character.adventuring-party",
  "location": "location.castle-ravenloft",
  "object": "object.strahd-dominion",
  "scene_type": "resolution",
  "prominence": "major",
  "pass_threshold": 1.0,
  "preconditions": [
    {
      "source": "scene.confronting-strahd",
      "outcome": "strahd-redeemed"
    }
  ],
  "world_change": [
    {
      "id": "strahd-redeemed",
      "description": "Strahd von Zarovich has been touched by love or sacrifice and the curse transforms rather than breaks"
    },
    {
      "id": "curse-transformed",
      "description": "The eternal darkness softens but does not wholly lift; Barovia is freed from Strahd's active dominion but remains cursed"
    }
  ],
  "tags": [
    "curse-of-strahd",
    "climax",
    "redemption"
  ],
  "connections": {
    "follows_from": [
      "scene.confronting-strahd"
    ],
    "contrasts_with": [
      "scene.strahd-defeated",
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
    "expectation": "The party expects the battle to be decided by force — that Strahd can only be stopped, not reached",
    "fear": "That mercy or love is not a tactical option in a fight for survival"
  },
  "character_state_after": {
    "emotional": "moved",
    "shift": "Witnessing Strahd's redemption does not feel like victory — it feels like grief that came too late, and a tenderness for what love costs when it arrives after centuries of darkness; the party carries a question they cannot answer: was it worth it"
  }
}
```

# Scene: Strahd Redeemed (Redemption Ending)

In the final moment, Ireena's love (or a character's sacrifice, or an unexpected act of mercy) touches something in Strahd that has been dead for centuries. For one moment, the vampire remembers Tatyana, remembers love, remembers what he was before the curse consumed him. Strahd chooses redemption. He releases his grip on Barovia. The curse transforms rather than breaks. The eternal darkness softens. The mist clears somewhat. Barovia remains a place of sorrow and shadow, but Strahd's active tyranny ends. He is no longer the Dark Lord—he becomes simply a fallen man seeking absolution he may never achieve. It is not a happy ending, but it is an ending that allows for hope.
