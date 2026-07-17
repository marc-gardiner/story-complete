```json
{
  "id": "scene.abbot-bargain-concluded",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "primary_character": "character.adventuring-party",
  "location": "location.abbey-of-saint-markovia",
  "object": "object.abbey-sanctuary",
  "scene_type": ["resolution", "happy-path"],
  "prominence": "major",
  "pass_threshold": 0.6,
  "preconditions": [
    {
      "source": "scene.vasilka-revealed",
      "outcome": "abbey-truth-known"
    }
  ],
  "world_change": [
    {
      "id": "abbot-stance-established",
      "description": "The party has accepted, rejected, or left open the Abbot's offer: help him acquire a bridal gown for Vasilka in exchange for raise dead (×3) and a healing boon — or declined and left the Abbey",
      "outcome_type": "signal"
    },
    {
      "id": "krezk-visit-complete",
      "description": "The party has fully explored Krezk and the Abbey; Burgomaster Krezkov's disposition toward them is established based on whether they acted well or ill within his village",
      "outcome_type": "state-change"
    },
    {
      "id": "abbey-boon-available",
      "description": "If the party accepted the Abbot's terms, the healing boon and raise dead capacity are available to them when they return with the gown",
      "outcome_type": "state-change"
    }
  ],
  "tags": [
    "curse-of-strahd",
    "krezk",
    "the-abbot",
    "moral-compromise",
    "bargain"
  ],
  "expected_outcomes": [
    {
      "id": "scene.abbot-bargain-concluded/o1",
      "outcome": "Party decision recorded: accepted, rejected, or deferred"
    },
    {
      "id": "scene.abbot-bargain-concluded/o2",
      "outcome": "Krezk standing established based on party conduct in the village"
    },
    {
      "id": "scene.abbot-bargain-concluded/o3",
      "outcome": "Abbey is bookmarked as a return location if the party accepted or intends to revisit"
    }
  ],
  "connections": {
    "follows_from": [
      "scene.vasilka-revealed"
    ],
    "contrasts_with": [],
    "rules_in_effect": []
  },
  "secondary_characters": [
    "character.the-abbot",
    "character.dmitri-krezkov"
  ],
  "character_state": {
    "emotional": "conflicted",
    "expectation": "The party must answer the Abbot's proposal — he has been serene and helpful and genuinely pleased by their presence, and he is also building a flesh golem from the bodies of his mongrelfolk congregation as a gift for Strahd",
    "fear": "That accepting legitimizes what he is doing; that refusing means losing the most powerful healer in Barovia at a point in the campaign where they will need exactly that"
  },
  "character_state_after": {
    "emotional": "resolved",
    "shift": "The Abbey visit ends. The party descends back to Krezk's quiet streets carrying whatever moral position they arrived at — acceptance, refusal, or the uncomfortable pragmatism of a deferred answer. The Abbot remains above them in his high place, still serene, still certain his plan will bring peace."
  }
}
```

# Scene: The Abbot's Bargain Concluded

The Abbot's offer is explicit: help him find a bridal gown worthy of a countess, and he will provide the party with three uses of raise dead and a healing boon sufficient to restore the party to full strength. He is not bargaining in bad faith — he genuinely believes giving Strahd what he wants is the kindest act available to Barovia, and he genuinely intends to honor the exchange.

The party now has to answer.

Accepting means hunting for a bridal gown — the Baroness of Vallaki owns one that the Abbot would consider acceptable — and returning to the Abbey with it. The moral cost is not the gown. The moral cost is participating in the project of giving Strahd a bride fashioned from the flesh of the Abbot's mongrelfolk. The party will have to live with what that means.

Refusing means leaving the Abbey with nothing but the knowledge of what is happening up here. The Abbot accepts refusal gracefully — he is disappointed but not hostile. He has waited centuries; he can wait longer.

Either way, Burgomaster Dmitri Krezkov is watching from below. How the party treated his people, and what they chose at the Abbey, will determine whether Krezk is a shelter or a door they cannot return through.

## Setup

- The Abbot has shown the party Vasilka and explained his reasoning
- His offer is fully stated: bridal gown in exchange for raise dead (×3) and healing
- The Burgomaster's household in the village below is aware the party visited the Abbey

## Expected Outcomes

- Party decision recorded: accepted, rejected, or deferred
- Krezk standing established based on party conduct in the village
- Abbey is bookmarked as a return location if the party accepted or intends to revisit

## When It Goes Wrong

- The party attempts to free or destroy Vasilka — the Abbot responds with overwhelming force; Cyrus Belview sounds an alarm; the mongrelfolk attack
- The party tells Krezkov what is happening in the Abbey — he is horrified but powerless; his despair becomes a burden the party carries
- The party accepts the offer but has no intention of honoring it — the Abbot will notice when enough time has passed
