```json
{
  "id": "scene.arabelle-missing",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "primary_character": "character.adventuring-party",
  "location": "location.vistani-camp-vallaki",
  "object": "object.vistani-hospitality",
  "scene_type": "threshold",
  "prominence": "major",
  "pass_threshold": 0.85,
  "preconditions": [
    "The party has made contact with the Vistani camp outside Vallaki"
  ],
  "world_change": [
    {
      "id": "arabelle-quest-begun",
      "description": "The party knows Arabelle is missing and Luvash needs their help to find her; the Vistani's goodwill is contingent on resolution"
    }
  ],
  "secondary_characters": [
    "character.luvash",
    "character.arrigal"
  ],
  "character_state": {
    "emotional": "alert",
    "expectation": "The party visits the Vistani camp outside Vallaki expecting the same hospitality as Tser Pool, or to follow up on Van Richten's mention of Arabelle",
    "fear": "That whatever has happened to Arabelle connects to forces larger than a missing child, and that helping will cost them something they cannot afford right now"
  },
  "character_state_after": {
    "emotional": "focused",
    "shift": "A child is missing. The party may have more context than the Vistani about where she is, which makes their role here uncomfortably close to someone who has information and is deciding whether to share it"
  },
  "expected_outcomes": [
    {
      "id": "scene.arabelle-missing/o1",
      "outcome": "The party learns from Luvash that Arabelle is missing and agrees to help locate her"
    },
    {
      "id": "scene.arabelle-missing/o2",
      "outcome": "The party observes Arrigal's anomalous calm and registers that he may know more than he is saying"
    },
    {
      "id": "scene.arabelle-missing/o3",
      "outcome": "If the party already has information about Van Richten's tower, they are now in possession of context that could resolve this scene immediately \u2014 but doing so will require explaining things about Van Richten they may not be ready to explain"
    }
  ],
  "connections": {
    "follows_from": [
      "scene.van-richten-identity-revealed"
    ],
    "leads_to": [
      "scene.arabelle-found"
    ],
    "contrasts_with": [],
    "rules_in_effect": [
      "rule.eternal-curse"
    ]
  },
  "tags": [
    "curse-of-strahd",
    "vistani",
    "arabelle",
    "threshold",
    "missing-person",
    "luvash"
  ]
}
```

# Scene: Arabelle Missing

## Setup

The Vistani camp outside Vallaki's walls is organized differently from the Tser Pool encampment — more permanent-feeling, more settled, with a different quality of tension. These are Vistani who have been outside the same town for a long time. The wagons are arranged with the precision of long practice. There is commerce happening with Vallaki's residents. There is also, today, a disturbance at the camp's center.

Luvash is audible before he is visible.

## The Interaction

Luvash is a large, expressive man who has misplaced the word "calm" and is not currently looking for it. His daughter Arabelle is gone. She was at the camp yesterday evening and she was not there this morning, and he has spent the intervening hours escalating from concerned to frantic and is now operating somewhere past frantic. He grabs at the party with the focused desperation of a parent who will enlist anyone who looks competent.

He describes Arabelle: small, seven years old, dark eyes, tends to wander, exceptionally bright. She has wandered before but never this far and never overnight. He has searched the immediate area. He has no leads. He needs people who know how to look for things that do not want to be found, or things that have been taken by someone who does not want them found.

Arrigal, Luvash's brother, stands slightly apart from all of this. He is watching. He is calm in a way that is, on inspection, more unsettling than Luvash's panic. If the party pays attention to Arrigal — asks him directly, watches his reactions, notices what he does not say — there is something there. He does not seem surprised by Arabelle's disappearance. He does not have the particular expression of a person hoping for good news. He has the expression of a person who already knows the shape of the situation and has decided not to share it.

Arrigal, if pressed, is evasive. He mentions that Arabelle sometimes goes to the forest alone. He mentions that children in Barovia learn to be careful. He does not mention Van Richten. He does not mention the tower.

If the party already knows about Van Richten's tower — which they may, from Van Richten himself — the situation is immediately clearer than it appears to Luvash. The party has information that Luvash does not. What they do with that information — and how quickly they share it — is a moral choice with social consequences.

## Expected Outcomes

- **Severity: blocking** — The party learns from Luvash that Arabelle is missing and agrees to help locate her
- **Severity: blocking** — The party observes Arrigal's anomalous calm and registers that he may know more than he is saying
- **Severity: warning** — If the party already has information about Van Richten's tower, they are now in possession of context that could resolve this scene immediately — but doing so will require explaining things about Van Richten they may not be ready to explain

## When It Goes Wrong

If the party tells Luvash immediately that Van Richten has Arabelle, he will go to the tower personally and with intent to harm. Van Richten will not welcome this. The encounter at the tower will be a confrontation between a frantic father and a defensive monster hunter, and the party will be responsible for both.

If the party refuses to engage with Arabelle's disappearance, Luvash's goodwill — and the camp's cooperative relationship with the party — evaporates. The Vistani are not a neutral force in Barovia and their hospitality is not guaranteed to extend to people who declined to help find a missing child.

## World Change

The Arabelle quest is now live. The party has a thread connecting Luvash's desperation, Arrigal's secrecy, and Van Richten's mention of a girl he has been watching for safety reasons. The tower is the destination. The question is how they navigate the competing interests converging there.

## Connections

Follows from: `scene.van-richten-identity-revealed`

Leads to: `scene.arabelle-found`

Objects involved: `object.vistani-hospitality` (the Vistani's cooperation is contingent on the party's response to this crisis)

Rules in effect: `rule.eternal-curse` (the danger to Arabelle is part of the broader vulnerability of everyone in Barovia)
