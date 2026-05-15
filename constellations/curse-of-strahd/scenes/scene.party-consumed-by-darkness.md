```json
{
  "id": "scene.party-consumed-by-darkness",
  "type": "scene",
  "version": "1.0",
  "status": "draft",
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
      "outcome": "party-defeated"
    }
  ],
  "world_change": [
    {
      "id": "party-defeated",
      "description": "The party has been defeated and destroyed by Strahd"
    },
    {
      "id": "strahd-triumphant",
      "description": "Strahd von Zarovich remains supreme in Barovia"
    }
  ],
  "tags": [
    "curse-of-strahd",
    "climax",
    "tragedy"
  ],
  "connections": {
    "follows_from": [
      "scene.confronting-strahd"
    ],
    "contrasts_with": [
      "scene.strahd-defeated"
    ],
    "rules_in_effect": []
  },
  "secondary_characters": [
    "character.strahd-von-zarovich"
  ],
  "character_state": {
    "emotional": "desperate",
    "expectation": "The party entered this battle believing their preparation had tipped the odds — that sacrifice plus artifacts plus allies equals a survivable fight",
    "fear": "That the math was always wrong, that Strahd in his own domain cannot be reduced to a calculation"
  },
  "character_state_after": {
    "emotional": "grief",
    "shift": "There is no after for the party — but for anyone who witnesses or survives adjacent to this ending, what remains is the particular grief of watching people who chose hope be consumed by the darkness they walked toward"
  }
}
```

# Scene: Party Consumed by Darkness (Tragedy Ending)

Despite their preparation, their artifacts, and their courage, the party fails. Strahd's power is too great. One by one, they fall. Van Richten falls. Ezmerelda falls. The Sunsword's light flickers and dies in the darkness. Strahd stands victorious. The curse deepens. Barovia becomes even darker, even colder. The party's bodies remain in the castle, joining the countless others who have tried and failed to overthrow the vampire lord. Barovia will remain cursed for another hundred years, waiting for heroes foolish or brave enough to try again.
