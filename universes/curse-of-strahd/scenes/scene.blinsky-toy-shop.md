```json
{
  "id": "scene.blinsky-toy-shop",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "primary_character": "character.adventuring-party",
  "location": "location.vallaki",
  "object": "object.blinsky-toys",
  "scene_type": "standard",
  "prominence": "moderate",
  "pass_threshold": 0.85,
  "preconditions": [
    "The party has entered Vallaki and has reason to explore its shops and market"
  ],
  "world_change": [
    {
      "id": "blinsky-connection-discovered",
      "description": "The party has examined Blinsky's disturbing toys and learned that a mysterious buyer commissions dolls resembling Ireena Kolyana — the connection to Strahd is now suspected or confirmed"
    }
  ],
  "secondary_characters": [
    "character.blinsky"
  ],
  "character_state": {
    "emotional": "uneasy",
    "expectation": "A toymaker's shop in a grim town — probably just grim toys",
    "fear": "That something about this place will make Ireena's situation more precarious than it already is"
  },
  "character_state_after": {
    "emotional": "disturbed",
    "shift": "The dolls make Strahd's obsession with Ireena feel personal and immediate in a way that abstract warnings did not — he has been watching her, perhaps for years"
  },
  "expected_outcomes": [
    {
      "id": "scene.blinsky-toy-shop/o1",
      "outcome": "The party understands that someone has been observing and documenting Ireena's appearance for decades — long enough to span lifetimes, which points to Strahd"
    },
    {
      "id": "scene.blinsky-toy-shop/o2",
      "outcome": "The party knows the orders are placed through a Vistani intermediary, which implies Strahd has Vistani agents in Vallaki"
    },
    {
      "id": "scene.blinsky-toy-shop/o3",
      "outcome": "Blinsky is not complicit — he is a craftsman in a dangerous town who cannot afford to refuse mysterious well-paying orders; he deserves sympathy, not punishment"
    }
  ],
  "connections": {
    "follows_from": [
      "scene.vallaki-arrival"
    ],
    "leads_to": [
      "scene.meeting-baron-vallakovich"
    ],
    "contrasts_with": [],
    "rules_in_effect": [
      "rule.strahd-dominion"
    ]
  },
  "tags": [
    "curse-of-strahd",
    "vallaki",
    "strahd-obsession"
  ]
}
```

# Scene: Blinsky's Toy Shop

## Setup

Vallaki has a toymaker. His name is Gadof Blinsky, and his motto — carved above the door — reads *"Is No Fun, Is No Blinsky!"* The shop smells of sawdust and lacquer. The shelves are crowded with lifelike dolls, mechanical clowns, and miniature gallows with tiny hanging figures. The craftsmanship is extraordinary. The subject matter is unsettling. Then one of you notices something that stops the breath: a doll on the highest shelf, dressed in a red gown, with auburn hair and features that are unmistakably Ireena Kolyana's face. It is not alone.

## The Interaction

Blinsky is cheerful in the way of someone who has long since stopped expecting cheer from the world and decided to manufacture it regardless. He is proud of his work. When the party asks about the Ireena dolls, his expression shifts — nervous, evasive, then resigned.

Someone has been commissioning them for years. He does not know who. The orders arrive, the coin arrives, and Blinsky makes the dolls. He assumes it is a wealthy patron with particular tastes. He does not ask questions. In Vallaki, people who ask the wrong questions visit the Baron's stockade.

The party can press him. A successful effort reveals that the dolls are collected by a Vistani man who comes to the shop once a season. The Vistani man never gives a name. The commission always specifies the same features: auburn hair, grey eyes, a red gown. The first order arrived decades before Ireena was born.

## Expected Outcomes

- **Severity: blocking** — The party understands that someone has been observing and documenting Ireena's appearance for decades — long enough to span lifetimes, which points to Strahd
- **Severity: blocking** — The party knows the orders are placed through a Vistani intermediary, which implies Strahd has Vistani agents in Vallaki
- **Severity: warning** — Blinsky is not complicit — he is a craftsman in a dangerous town who cannot afford to refuse mysterious well-paying orders; he deserves sympathy, not punishment

## When It Goes Wrong

If the party confronts Blinsky aggressively or threatens him, he shuts down entirely — he has survived Vallaki's paranoid rule by giving authorities nothing to use against him, and a threatening stranger registers as the same threat. He will call for the watch.

If Ireena herself enters the shop and sees the dolls, the scene becomes emotionally charged in a way that may break her composure. The visual proof that Strahd has been cataloguing her across lifetimes is more horrifying than any verbal warning.

If the party attempts to buy or destroy all the dolls, Blinsky will simply make more when the next order arrives. The commission cannot be stopped by clearing the inventory.

## World Change

The party now knows that Strahd's fixation on Ireena is not a recent impulse but a decades-long obsession documented in physical objects distributed across Barovia. The Vistani's role in his spy network is confirmed by the delivery arrangement. Blinsky is an unwitting participant in something far larger than a toymaker's commission.

## Connections

Follows from: `scene.vallaki-arrival` — the party is exploring Vallaki for the first time.

Leads to: `scene.meeting-baron-vallakovich` — the party has more context about Vallaki's dark economy of compliance.

Objects involved: `object.blinsky-toys` — the dolls are the primary artifact of this scene.

Rules in effect: `rule.strahd-dominion` — Strahd's reach extends into Vallaki through proxies and commissioned obsessions.
