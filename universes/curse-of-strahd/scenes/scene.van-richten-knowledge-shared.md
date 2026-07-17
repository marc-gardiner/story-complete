```json
{
  "id": "scene.van-richten-knowledge-shared",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "primary_character": "character.adventuring-party",
  "location": "location.blue-water-inn",
  "object": "object.expert-hunter",
  "scene_type": ["resolution", "happy-path"],
  "prominence": "major",
  "pass_threshold": 0.7,
  "preconditions": [
    {
      "source": "scene.van-richten-identity-revealed",
      "outcome": "van-richten-unmasked"
    }
  ],
  "world_change": [
    {
      "id": "strahd-intelligence-delivered",
      "description": "Van Richten shares what he knows: Strahd's weaknesses, the three profane items (Icon of Ravenloft, Tome of Strahd, Sunsword), the Tarokka prophecy's role, and the Dark Powers that anchor him to Barovia",
      "outcome_type": "signal"
    },
    {
      "id": "van-richten-cover-blown",
      "description": "Van Richten's Rictavio identity is no longer viable in Vallaki; he will relocate to his tower north of the lake and can be found there",
      "outcome_type": "state-change"
    },
    {
      "id": "party-has-expert-contact",
      "description": "The party has a named contact — the greatest living vampire hunter — who will consult with them if they come to his tower",
      "outcome_type": "state-change"
    }
  ],
  "tags": [
    "curse-of-strahd",
    "vallaki",
    "van-richten",
    "intelligence"
  ],
  "expected_outcomes": [
    {
      "id": "scene.van-richten-knowledge-shared/o1",
      "outcome": "Party receives the intelligence briefing: three items, Dark Powers, Ireena's significance, Strahd's known weaknesses"
    },
    {
      "id": "scene.van-richten-knowledge-shared/o2",
      "outcome": "Van Richten relocates to his tower; the party has a contact point"
    },
    {
      "id": "scene.van-richten-knowledge-shared/o3",
      "outcome": "The party's next direction is clearer — the artifact hunt has a framework"
    }
  ],
  "connections": {
    "follows_from": [
      "scene.van-richten-identity-revealed"
    ],
    "contrasts_with": [],
    "rules_in_effect": []
  },
  "secondary_characters": [
    "character.rudolph-van-richten"
  ],
  "character_state": {
    "emotional": "alert",
    "expectation": "The party knows who Van Richten is — now they need what he knows. He will share it, but on his terms, with the economy of a man who has learned not to waste effort on people who will not survive the week",
    "fear": "That he knows too much — that his intelligence will make the scale of the threat more legible and therefore more terrifying; that the party will leave this conversation less confident than they arrived"
  },
  "character_state_after": {
    "emotional": "focused",
    "shift": "The briefing ends. The party now understands the structure of what they are up against: the Tarokka reading, the three items, the Dark Powers, the anchoring mechanism. It is not comforting information. It is precise information, which is a different kind of useful. Van Richten tells them where he will be if they need him — his tower, north of the lake — and makes no promises beyond availability."
  }
}
```

# Scene: Van Richten's Knowledge Shared

Rudolf van Richten drops the Rictavio fiction and gives the party what it is most useful for him to give: everything he knows about Strahd. This is not a warmth-driven confession. He has been in Barovia watching and waiting, and the party is the most promising thing he has seen. He will invest his knowledge in them because it is the best available use of it.

He explains the structure of Strahd's prison: the Dark Powers of Barovia keep Strahd anchored here, which means Strahd cannot be permanently destroyed without addressing that anchoring mechanism. He explains the three objects the Tarokka reading pointed to — the Icon of Ravenloft, the Tome of Strahd, and the Sunsword. He tells them about the curse on Ireena, what Strahd wants from her, and why that matters to the final confrontation. He tells them about his history with the vampire, and the student he lost, and why he has been hiding rather than hunting.

When he finishes, he tells them his cover is blown and he will move to his tower north of Lake Zarovich. They can find him there.

## Setup

- Van Richten's identity has been revealed in the previous scene
- The Blue Water Inn is the setting — this is a private conversation, not a public one
- Urwin Martikov and the Keepers of the Feather are nearby; they are aware Van Richten is real and will not interfere

## Expected Outcomes

- Party receives the intelligence briefing: three items, Dark Powers, Ireena's significance, Strahd's known weaknesses
- Van Richten relocates to his tower; the party has a contact point
- The party's next direction is clearer — the artifact hunt has a framework

## When It Goes Wrong

- Van Richten is interrupted before he finishes — guards, or Strahd's agents, or the Wachter brothers stumbling in drunk
- Van Richten shares the intelligence but refuses to commit further — he tells them where his tower is but makes clear he will not fight alongside them
- The party pushes Van Richten too hard on his past failures; he closes off and gives them less than he knows
