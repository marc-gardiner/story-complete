```json
{
  "id": "scene.doru-confrontation",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "primary_character": "character.adventuring-party",
  "location": "location.village-of-barovia",
  "object": "object.strahd-dominion",
  "scene_type": "standard",
  "prominence": "moderate",
  "pass_threshold": 0.85,
  "preconditions": [
    {
      "source": "scene.meeting-father-donavich",
      "outcome": "donavich-met"
    }
  ],
  "world_change": [
    {
      "id": "doru-resolved",
      "description": "Doru's fate has been decided — slain, freed, or left imprisoned — affecting Father Donavich's arc and the village's spiritual state"
    }
  ],
  "secondary_characters": [
    "character.doru",
    "character.father-donavich"
  ],
  "character_state": {
    "emotional": "conflicted",
    "expectation": "The party expects to find something monstrous below; they are less prepared for something that also seems like a person",
    "fear": "That the right thing to do and the kind thing to do are not the same thing"
  },
  "character_state_after": {
    "emotional": "heavy",
    "shift": "The party has made a decision that cannot be unmade, for someone else's son, in front of that someone else — and they will carry the weight of whatever they chose"
  },
  "expected_outcomes": [
    {
      "id": "scene.doru-confrontation/o1",
      "outcome": "The party reaches a resolution on Doru's fate — one of the three available outcomes is selected and enacted"
    },
    {
      "id": "scene.doru-confrontation/o2",
      "outcome": "The party learns from Doru about the failed expedition in more detail than Donavich could provide, including the involvement of a mysterious old man"
    },
    {
      "id": "scene.doru-confrontation/o3",
      "outcome": "If Doru is slain, Father Donavich's grief either breaks him completely or, paradoxically, begins to restore his faith — the resolution of uncertainty can do that to a person"
    }
  ],
  "connections": {
    "follows_from": [
      "scene.meeting-father-donavich"
    ],
    "leads_to": [
      "scene.departure-to-vallaki"
    ],
    "contrasts_with": [],
    "rules_in_effect": [
      "rule.servants-of-strahd",
      "rule.eternal-curse"
    ]
  },
  "tags": ["curse-of-strahd", "village-of-barovia", "moral-choice", "vampire", "npc-fate"]
}
```

# Scene: The Doru Confrontation

## Setup

The undercroft beneath the church is reached through a trapdoor behind the altar. The descent is short — a ladder, stone walls, a low ceiling. The smell arrives before anything else: old blood, mold, something organic and wrong. At the far end of the undercroft, chained to a ring in the wall with what looks like an improvised but determined effort, is Doru.

He looks like a young man who has been sick for a long time. He is thin. His eyes are the eyes of a vampire spawn — wrong color, wrong light — but in some moments, when he speaks quietly and carefully, there is something behind them that is recognizably a person trying very hard to hold on to something.

## The Interaction

Doru is aware of the party before they finish descending. He presses himself against the far wall, as far from them as the chains allow. He tells them, in a rapid, controlled voice, that they should not come closer. He is managing himself with enormous effort. He has been managing himself for months. He does not ask to be freed. He does not ask for anything, because he knows what he is and what he does when the hunger gets above a certain threshold.

He is willing to talk. He tells them about the expedition: how the stranger who organized it (he doesn't know Van Richten's name, only describes him as an old man with a haunted face who said he knew how to kill Strahd) disappeared before they reached the castle. How the group went in anyway because they were already there and already afraid and going forward felt more survivable than going back. How Strahd was waiting for them, utterly unsurprised.

He describes what happened in the castle in short, careful sentences. Most of the party from the village died. Doru doesn't know exactly when he stopped being himself and started being this.

The party must now decide. The options available to them are genuine: they can destroy Doru cleanly and mercifully. They can attempt to restore his humanity, which requires a specific ritual component that is not currently available. They can leave him imprisoned, which means leaving Father Donavich in this frozen purgatory indefinitely. Each option has consequences, and Father Donavich is present for all of them.

## Expected Outcomes

- **Severity: blocking** — The party reaches a resolution on Doru's fate — one of the three available outcomes is selected and enacted
- **Severity: blocking** — The party learns from Doru about the failed expedition in more detail than Donavich could provide, including the involvement of a mysterious old man
- **Severity: warning** — If Doru is slain, Father Donavich's grief either breaks him completely or, paradoxically, begins to restore his faith — the resolution of uncertainty can do that to a person

## When It Goes Wrong

If the party attempts to free Doru without a means of restoring his humanity, the hunger wins immediately. Doru attacks. He is not the most dangerous creature in Barovia but he is more dangerous than a man, and the context of where they are and who is watching makes a fight here particularly grim.

If the party leaves Doru imprisoned without resolving anything, this scene remains incomplete. Donavich will ask about them in every subsequent interaction with the village, and word travels in small communities. The unresolved situation hangs in the background of every Barovia village scene until it is closed.

If a party member expresses contempt for Doru — treats him as simply a monster to be put down with no acknowledgment of his personhood — Father Donavich will not forget. He will provide the minimum cooperation with the party in future encounters, and nothing more.

## World Change

Doru's fate is now fixed. Whatever the party chose, the world has registered it. If he is slain, the undercroft is silent for the first time in months. If left imprisoned, that silence is still unavailable. Donavich's arc will proceed from this point differently depending on the outcome, but in all cases, the party has been forced to make a decision about what mercy looks like in a land where the usual merciful options are not on the table.

## Connections

Follows from: `scene.meeting-father-donavich`

Leads to: `scene.departure-to-vallaki`

Objects involved: `object.strahd-dominion` (Doru's condition is a direct product of Strahd's power over those who challenge him)

Rules in effect: `rule.servants-of-strahd` (Doru is, technically, one of Strahd's servants — even an unwilling one)
