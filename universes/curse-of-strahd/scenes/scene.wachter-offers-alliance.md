```json
{
  "id": "scene.wachter-offers-alliance",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "primary_character": "character.adventuring-party",
  "location": "location.wachterhaus",
  "object": "object.festival-of-blazing-sun",
  "scene_type": "standard",
  "prominence": "moderate",
  "pass_threshold": 0.85,
  "preconditions": [
    {
      "source": "scene.meeting-lady-wachter",
      "outcome": "wachter-alliance-offered"
    }
  ],
  "world_change": [
    {
      "id": "vallaki-allegiance-declared",
      "description": "The party has declared or withheld allegiance to Lady Wachter's faction, shaping the political future of Vallaki"
    }
  ],
  "secondary_characters": [
    "character.lady-wachter"
  ],
  "character_state": {
    "emotional": "conflicted",
    "expectation": "The party must weigh two imperfect options — a delusional tyrant and a capable devil-worshipper — and decide which Vallaki serves their larger purpose better",
    "fear": "That either choice installs a leader who will, in a different way, harm the people they have been trying to protect"
  },
  "character_state_after": {
    "emotional": "committed",
    "shift": "The choice has been made. In Barovia, choices without good options are the standard, and the party is learning to make them without paralysis"
  },
  "expected_outcomes": [
    {
      "id": "scene.wachter-offers-alliance/o1",
      "outcome": "The party declares a political position on the Vallaki power struggle"
    },
    {
      "id": "scene.wachter-offers-alliance/o2",
      "outcome": "Lady Wachter understands clearly where the party stands, which shapes all subsequent Wachterhaus interactions"
    },
    {
      "id": "scene.wachter-offers-alliance/o3",
      "outcome": "The party should understand that whatever they choose, neither faction in Vallaki is entirely safe — both the Baron and Lady Wachter are dangerous to leave as enemies"
    }
  ],
  "connections": {
    "follows_from": [
      "scene.meeting-lady-wachter"
    ],
    "leads_to": [
      "scene.festival-of-blazing-sun"
    ],
    "contrasts_with": [],
    "rules_in_effect": [
      "rule.dark-powers-corruption",
      "rule.eternal-curse"
    ]
  },
  "tags": ["curse-of-strahd", "vallaki", "politics", "moral-choice", "lady-wachter", "faction"]
}
```

# Scene: The Alliance Decision

## Setup

Lady Wachter does not rush the party. She has the patience of someone who has waited this long and understands that a decision made under pressure is a decision that can be unmade. She has refilled the wine. She is prepared to hear questions.

This is the scene where the party decides what kind of Vallaki they want to leave behind when they move on to the next chapter of their mission.

## The Interaction

Lady Wachter presents the terms of the alliance clearly and without embellishment. What she offers: intelligence on the Baron's movements and guard rotations, the loyalty of the Wachter household's staff and retainers during any confrontation, and the political legitimacy that the Wachter name provides in Vallaki's institutional memory. After the transition, she will govern the town practically and without unnecessary cruelty. She will stop the mandatory festivals. She will release the stockade prisoners. She believes Vallaki can survive under Strahd's dominion if it stops provoking him with theatrical gestures.

What she asks: the party's visible presence during the removal of the Baron, which she frames as arrest rather than assassination unless the Baron makes that impossible. Their endorsement, however brief, of the transition. Their agreement not to interfere with how she runs Vallaki after they leave.

The party's options are:

They can accept the alliance and proceed. This leads to the Baron's removal and Lady Wachter's rule. Vallaki will be safer and more competently managed. It will also be governed by someone with dark religious commitments that the party has not fully mapped.

They can reject the alliance and side openly with the Baron. This closes Lady Wachter as an asset, puts them in a more tenuous political position as outsiders defending an unpopular ruler, and means the status quo continues — which means the stockade prisoners remain imprisoned, the festivals continue, and Vallaki's political situation remains unstable.

They can attempt to remove both power centers and support a third option — Father Lucian, or a democratic town council, or simple departure without taking a position. Lady Wachter will respond to this with a polite but complete withdrawal of cooperation.

They can attempt to manipulate the situation — accept the alliance but sabotage it, or play both sides. Lady Wachter has been playing politics in Barovia longer than most. She will notice.

## Expected Outcomes

- **Severity: blocking** — The party declares a political position on the Vallaki power struggle
- **Severity: blocking** — Lady Wachter understands clearly where the party stands, which shapes all subsequent Wachterhaus interactions
- **Severity: warning** — The party should understand that whatever they choose, neither faction in Vallaki is entirely safe — both the Baron and Lady Wachter are dangerous to leave as enemies

## When It Goes Wrong

If the party attempts to extract information from Lady Wachter while giving nothing in return — treating the meeting as an intelligence opportunity rather than a political negotiation — she will provide very little. She is not naive. Information is currency and she does not spend it without receiving something of equal value.

If the party takes too long to decide and the festival arrives without a declared position, events will force a position on them. The festival either proceeds (Baron's narrative wins) or is disrupted (creating an opening for Lady Wachter to act unilaterally). The party ends up reactive rather than proactive.

## World Change

Vallaki's political trajectory is set. The path toward the festival scene is now conditioned by the party's choice here — whether they enter the festival as Baron loyalists, as Wachter agents, or as uncommitted outsiders. `condition.vallaki-political-crisis` is produced when the alliance decision creates forward momentum toward a change of power.

Condition produced: `condition.vallaki-political-crisis`

## Connections

Follows from: `scene.meeting-lady-wachter`

Leads to: `scene.festival-of-blazing-sun`

Objects involved: `object.festival-of-blazing-sun` (the festival is the flashpoint around which all Vallaki politics turns)

Rules in effect: `rule.dark-powers-corruption`, `rule.eternal-curse`
