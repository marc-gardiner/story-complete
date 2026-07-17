```json
{
  "id": "scene.vasilka-revealed",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "primary_character": "character.adventuring-party",
  "location": "location.abbey-of-saint-markovia",
  "object": "object.abbey-sanctuary",
  "scene_type": "standard",
  "prominence": "moderate",
  "pass_threshold": 0.85,
  "preconditions": [
    {
      "source": "scene.meeting-the-abbot",
      "outcome": "abbot-met"
    }
  ],
  "world_change": [
    {
      "id": "abbey-truth-known",
      "description": "The party knows the full extent of The Abbot's project and must decide whether to help, hinder, or ignore it"
    }
  ],
  "secondary_characters": [
    "character.the-abbot",
    "character.cyrus-belview"
  ],
  "character_state": {
    "emotional": "apprehensive",
    "expectation": "The party expects to see some evidence of The Abbot's project — the bride he mentioned — but imagines something abstract, unfinished",
    "fear": "That the thing in the room will be recognizably human enough to make what The Abbot is doing undeniable"
  },
  "character_state_after": {
    "emotional": "horrified",
    "shift": "The horror is not that The Abbot is evil — he is not, or was not — but that something that started with the intention to help has produced this; the party must now decide what to do with that knowledge"
  },
  "expected_outcomes": [
    {
      "id": "scene.vasilka-revealed/o1",
      "outcome": "The party has seen Vasilka and understands that The Abbot's bride project is real, completed to near-finality, and genuinely intended as charity"
    },
    {
      "id": "scene.vasilka-revealed/o2",
      "outcome": "The party must make a working decision about their relationship to The Abbot's project before leaving this room"
    },
    {
      "id": "scene.vasilka-revealed/o3",
      "outcome": "Any party member who expresses sympathy for Vasilka directly in The Abbot's presence causes him genuine confusion; he does not understand what there is to sympathize with — she is nearly perfect, he says"
    }
  ],
  "connections": {
    "follows_from": [
      "scene.meeting-the-abbot"
    ],
    "leads_to": [],
    "contrasts_with": [],
    "rules_in_effect": [
      "rule.dark-powers-corruption"
    ]
  },
  "tags": ["curse-of-strahd", "abbey", "the-abbot", "vasilka", "moral-choice", "horror"]
}
```

# Scene: Vasilka Revealed

## Setup

The Abbot leads the party through a back corridor of the Abbey, past rooms where mongrelfolk stir and mumble behind closed doors. He is explaining something as he walks — the theological underpinning of his project, perhaps, or the precise measurements he has settled on for the final assembly. His voice is calm and detailed in the way of someone describing a carpentry project. Then he opens a door.

## The Interaction

Vasilka stands in the centre of the room. She is almost beautiful. The key word is almost. She has been assembled from women who are no longer alive to object, stitched together with workmanship so precise it is almost surgical and so wrong it is almost sacrilege. She holds herself upright with the blankness of a creature learning what personhood means from the outside. She watches the party. Her eyes are aware. That is the worst part.

The Abbot speaks about her with pride and tenderness. He tells the party her name. He explains that she is nearly complete — he needs only the dress, the final touch, the presentation layer — and then he can give Strahd what Strahd has always wanted. He believes, with complete sincerity, that she is the answer to Barovia's suffering.

Cyrus Belview hovers near the doorway, watching the party's faces, alert to disapproval in the way of someone who has learned that disapproval from visitors tends to end in conflict.

The party is not in physical danger in this room. The danger is more specific: they are being asked to look at what The Abbot has built, understand that he sees it as an act of love, and choose a response. Helping him means accepting that Vasilka is a means to an end. Refusing him means losing the Abbey's resources and possibly making an enemy of one of the most powerful beings in Barovia. Finding a third path — trying to redirect The Abbot, or to help Vasilka herself — will require more from them than either the easy yes or the easy no.

Vasilka, if the party speaks to her directly, answers in short sentences. She knows she is being built for someone. She does not know what she feels about it.

## Expected Outcomes

- **Severity: blocking** — The party has seen Vasilka and understands that The Abbot's bride project is real, completed to near-finality, and genuinely intended as charity
- **Severity: blocking** — The party must make a working decision about their relationship to The Abbot's project before leaving this room
- **Severity: warning** — Any party member who expresses sympathy for Vasilka directly in The Abbot's presence causes him genuine confusion; he does not understand what there is to sympathize with — she is nearly perfect, he says

## When It Goes Wrong

If the party attempts to take Vasilka out of the Abbey, The Abbot will block them — not violently, but with absolute certainty. She is not finished, he explains, and presenting her before she is complete would be counterproductive. He is not negotiating. He is explaining a fact.

If a party member attempts to destroy Vasilka out of mercy, the result is combat with The Abbot, and the party will lose. Vasilka herself does not resist destruction, which makes the attempt feel worse rather than better.

## World Change

The party now possesses a fully formed moral problem. The Abbey is no longer a symbol of sanctuary — it is the site of The Abbot's project, and whatever the party does next carries the weight of that knowledge. The decision they make here will shape their relationship to Krezk, to The Abbot's resources, and to the question of what it means to try to help in a land where help tends to produce new horrors.

## Connections

Follows from: `scene.meeting-the-abbot`

Objects involved: `object.refuge-sought` (the Abbey promised safety; what it offers instead is a moral reckoning)

Rules in effect: `rule.dark-powers-corruption` (Vasilka is the visible result of a celestial being slowly consumed by Barovia's darkness — the curse does not only corrupt the wicked)
