```json
{
  "id": "scene.arabelle-found",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "primary_character": "character.adventuring-party",
  "location": "location.van-richtens-tower",
  "object": "object.expert-hunter",
  "scene_type": ["resolution", "happy-path"],
  "prominence": "major",
  "pass_threshold": 0.85,
  "preconditions": [
    {
      "source": "scene.arabelle-missing",
      "outcome": "arabelle-quest-begun"
    }
  ],
  "world_change": [
    {
      "id": "arabelle-located",
      "description": "Arabelle has been found alive at Van Richten's Tower; her fate now rests with the party's choices about Van Richten and the Vistani"
    }
  ],
  "secondary_characters": [
    "character.arabelle",
    "character.rudolph-van-richten"
  ],
  "character_state": {
    "emotional": "tense",
    "expectation": "The party expects to find Arabelle and bring her back to the camp; the complication they did not fully anticipate is what Van Richten's reasons were",
    "fear": "That either Van Richten's motives are darker than presented, or that returning Arabelle to the Vistani camp puts her in more danger than leaving her with Van Richten"
  },
  "character_state_after": {
    "emotional": "heavy",
    "shift": "The party has resolved the immediate question of where Arabelle is, but opened a larger question about what she is — and what Barovia has planned for her"
  },
  "expected_outcomes": [
    {
      "id": "scene.arabelle-found/o1",
      "outcome": "Arabelle is found alive and unharmed at Van Richten's Tower"
    },
    {
      "id": "scene.arabelle-found/o2",
      "outcome": "The party receives Van Richten's explanation and his concerns about Arrigal"
    },
    {
      "id": "scene.arabelle-found/o3",
      "outcome": "The party makes a decision about Arabelle's immediate future that respects both Van Richten's intelligence and Luvash's parental authority — these are not the same thing"
    }
  ],
  "connections": {
    "follows_from": [
      "scene.arabelle-missing"
    ],
    "leads_to": [
      "scene.ezmerelda-joins"
    ],
    "contrasts_with": [],
    "rules_in_effect": [
      "rule.tarokka-fate-binding",
      "rule.eternal-curse"
    ]
  },
  "tags": ["curse-of-strahd", "van-richtens-tower", "arabelle", "resolution", "van-richten", "vistani"]
}
```

# Scene: Arabelle Found

## Setup

Van Richten's Tower stands at the edge of Lake Zarovich — a structure that is old in a way that predates the current darkness in Barovia, which means it has a different quality of age to it. Slightly removed from the worst of things. The approach is visible for some distance, and Van Richten, if he is in residence, will know the party is coming before they arrive.

The tower has defenses. They are modest but indicate a level of technical ingenuity — someone who knows what threatens them and has spent time thinking about how to deter it. The party can be received as guests or they can fight their way in; Van Richten will not appreciate the second option and will be more prepared for it than they expect.

## The Interaction

When the party enters the tower, Arabelle is there. She is fine — she is, in fact, displaying the particular self-possession of a child who has decided that her situation is interesting rather than frightening and who is currently in the middle of asking Van Richten a long series of questions he is doing his level best to answer honestly.

Van Richten explains what happened. He did not abduct Arabelle. He found her near the tower after she had followed his wagon at a distance from the camp — she had, apparently, been watching him for some time before deciding to make contact. He kept her at the tower because he had not yet determined whether returning her to the camp was safe. He has reason to believe that Arrigal is in contact with Strahd's agents. He believes Arabelle may be the subject of a fate that people with that kind of contact might want to exploit.

Arabelle listens to this explanation with the expression of someone hearing a summary that covers the main points but misses some nuance. She is seven years old and she is, unmistakably, unusual. The party will have their own impression of exactly how unusual.

The party must now choose: take Arabelle back to Luvash immediately, which means a direct confrontation with the question of Arrigal; broker some arrangement that keeps Arabelle safer while respecting Luvash's legitimate parental authority; or find a third option. Van Richten has opinions about all of these and will share them if asked, but he is not the one who has to execute whatever is decided.

## Expected Outcomes

- **Severity: blocking** — Arabelle is found alive and unharmed at Van Richten's Tower
- **Severity: blocking** — The party receives Van Richten's explanation and his concerns about Arrigal
- **Severity: warning** — The party makes a decision about Arabelle's immediate future that respects both Van Richten's intelligence and Luvash's parental authority — these are not the same thing

## When It Goes Wrong

If the party forces their way into the tower aggressively, Van Richten interprets this as carelessness or hostility and his cooperation level drops. He releases Arabelle but provides minimal information about his concerns. The party will need to piece together the Arrigal thread independently.

If the party takes Arabelle directly back to the camp without warning Luvash about Van Richten's Arrigal concerns, Arrigal's access to Arabelle is unrestricted. The situation that Van Richten feared is now more likely.

If the party asks Arabelle directly what she wants, she will tell them clearly and without the performance of childish uncertainty. Her answer will be relevant and should be weighted accordingly.

## World Change

Arabelle is located and her immediate safety is resolved one way or another. Van Richten's concerns about Arrigal are now the party's concerns. The connection between the Vistani camp and Strahd's intelligence network is a live question. The party's relationship with Van Richten has either been strengthened or damaged by how they handled the tower encounter.

## Connections

Follows from: `scene.arabelle-missing`

Leads to: `scene.ezmerelda-joins` (Ezmerelda's relationship with Van Richten and the tower creates a natural connection to the next ally recruitment)

Objects involved: `object.expert-hunter` (Van Richten's expertise is the reason Arabelle is at the tower and why his concerns about Arrigal carry weight)

Rules in effect: `rule.tarokka-fate-binding` (Arabelle's significance in Barovia's fate-structure is part of why this situation is more complicated than a simple missing child case), `rule.eternal-curse`
