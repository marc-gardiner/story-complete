```json
{
  "id": "scene.argynvostholt-arrival",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "primary_character": "character.adventuring-party",
  "location": "location.argynvostholt",
  "object": "object.strahd-dominion",
  "scene_type": "threshold",
  "prominence": "moderate",
  "pass_threshold": 0.8,
  "preconditions": [
    "The party has left Vallaki and is travelling the roads of Barovia"
  ],
  "world_change": [
    {
      "id": "argynvostholt-entered",
      "description": "The party is inside Argynvostholt and has encountered the undead knights of the Order of the Silver Dragon"
    }
  ],
  "secondary_characters": [],
  "character_state": {
    "emotional": "awed",
    "expectation": "Ruins \u2014 another abandoned structure in a land full of them \u2014 but this one is large, and large ruins mean large dangers",
    "fear": "That the dead knights within will not distinguish between the party and the enemies they have been standing vigil against for centuries"
  },
  "character_state_after": {
    "emotional": "sobered",
    "shift": "The revenants are not enemies and not allies \u2014 they are something in between, trapped in a purpose that has outlasted its context; the party understands they are walking through someone else's unfinished war"
  },
  "expected_outcomes": [
    {
      "id": "scene.argynvostholt-arrival/o1",
      "outcome": "The party is inside Argynvostholt and has made initial contact with the revenants without triggering hostilities"
    },
    {
      "id": "scene.argynvostholt-arrival/o2",
      "outcome": "The party understands that the building is occupied by the undead knights of the Order of the Silver Dragon, and that these revenants have a specific purpose they have not yet abandoned"
    },
    {
      "id": "scene.argynvostholt-arrival/o3",
      "outcome": "If the party answered the revenant's question with anything that implied ambiguity about their relationship to Strahd, they are navigating the building under suspicion; this will complicate the conversation with Vladimir"
    }
  ],
  "connections": {
    "follows_from": [
      "scene.departure-to-vallaki"
    ],
    "leads_to": [
      "scene.meeting-vladimir-horngaard"
    ],
    "contrasts_with": [],
    "rules_in_effect": [
      "rule.darkness-eternal",
      "rule.eternal-curse"
    ]
  },
  "tags": [
    "curse-of-strahd",
    "argynvostholt",
    "revenants",
    "order-of-silver-dragon",
    "threshold",
    "undead"
  ]
}
```

# Scene: Entering Argynvostholt

## Setup

Argynvostholt is not a ruin in the way Barovia's other abandoned structures are ruins. It was built to last. The stone is good, the walls are thick, and the building's bones are sound. What has failed here is not the architecture but the purpose — the Order of the Silver Dragon fought and died in these halls and never received permission to stop. The decay is not physical; it is the particular deterioration of something that has been waiting too long for an ending.

The approach is through overgrown grounds that were once formal. The main gate hangs open. The courtyard beyond it is empty in the way of a space that is being watched rather than abandoned.

## The Interaction

The party enters through the gate and finds the entrance hall in order — dusty, cold, but orderly. The furniture has not been disturbed. The armour stands on the walls. Candles burn in sconces without any visible source of flame or any accumulation of wax below them.

The revenant appears in the corridor ahead. It is armoured in the style of a century past, its face what a knight's face becomes after long undeath — pale, still, carrying the absolute conviction of someone who died for something and will not stop until that something is resolved. It raises a gauntleted hand. Not a threat. A halt.

It asks what they want here. Not who they are. What they want.

The party's answer determines whether they walk freely through Argynvostholt or whether every room they enter is contested. The revenants are not hostile by nature — they are purposeful. They are the remaining knights of the Order of the Silver Dragon, continuing their vigil against Strahd. If the party names Strahd as their enemy, the revenant will consider this. If the party says they are looking for Vladimir, the revenant's expression does not change, but it steps aside.

There are other revenants in the building. They are aware of the party's presence. They will not attack unless the party attempts to damage the structure, take items that belonged to the Order, or show allegiance to Strahd. Within those limits, Argynvostholt is navigable.

## Expected Outcomes

- **Severity: blocking** — The party is inside Argynvostholt and has made initial contact with the revenants without triggering hostilities
- **Severity: blocking** — The party understands that the building is occupied by the undead knights of the Order of the Silver Dragon, and that these revenants have a specific purpose they have not yet abandoned
- **Severity: warning** — If the party answered the revenant's question with anything that implied ambiguity about their relationship to Strahd, they are navigating the building under suspicion; this will complicate the conversation with Vladimir

## When It Goes Wrong

If the party attacks the revenant in the entrance hall, the entire building responds. Every revenant in Argynvostholt will converge on the party's position. These are experienced fighters in good armour; the fight will not go well. The party can retreat, but Argynvostholt will be closed to them until they demonstrate, through significant action, that they deserve reconsideration.

If the party attempts to loot anything from the Order's armory or the decorated halls, the same response applies. The revenants do not accept the excuse that the Order is dead and the property therefore ownerless. They are the Order. They are not dead. Not yet.

## World Change

Argynvostholt is open to the party. The revenants are aware of them and have made a provisional assessment. The path to Vladimir Horngaard, who controls whether any of the Order's purpose can be resolved, is now accessible.

## Connections

Follows from: `scene.departure-to-vallaki`

Leads to: `scene.meeting-vladimir-horngaard`

Objects involved: `object.strahd-dominion` (Argynvostholt sits within Strahd's domain but resists his influence — it is one of the few spaces in Barovia that is actively hostile to him, and that hostility is the party's potential leverage)

Rules in effect: `rule.darkness-eternal` (the revenants persist because Barovia's darkness sustains undeath indefinitely), `rule.eternal-curse`
