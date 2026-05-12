```json
{
  "id": "scene.strahd-redeemed",
  "type": "scene",
  "version": "1.0",
  "status": "draft",
  "owned_by": "curse-of-strahd",
  "primary_character": "character.returning-student",
  "secondary_characters": ["character.strahd-von-zarovich", "character.ireena-kolyana"],
  "location": "location.castle-ravenloft",
  "object": "object.curse-boundary",
  "scene_type": "redemption",
  "prominence": "major",
  "pass_threshold": 1.0,
  "tags": ["curse-of-strahd", "climax", "redemption"],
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
  "preconditions": [
    { "source": "scene.confronting-strahd", "outcome": "strahd-redeemed" }
  ],
  "connections": {
    "follows_from": ["scene.confronting-strahd"],
    "contrasts_with": ["scene.strahd-defeated", "scene.party-consumed-by-darkness"],
    "rules_in_effect": []
  }
}
```

# Scene: Strahd Redeemed (Redemption Ending)

In the final moment, Ireena's love (or a character's sacrifice, or an unexpected act of mercy) touches something in Strahd that has been dead for centuries. For one moment, the vampire remembers Tatyana, remembers love, remembers what he was before the curse consumed him. Strahd chooses redemption. He releases his grip on Barovia. The curse transforms rather than breaks. The eternal darkness softens. The mist clears somewhat. Barovia remains a place of sorrow and shadow, but Strahd's active tyranny ends. He is no longer the Dark Lord—he becomes simply a fallen man seeking absolution he may never achieve. It is not a happy ending, but it is an ending that allows for hope.
