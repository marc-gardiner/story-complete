```json
{
  "id": "scene.krezk-arrival",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "primary_character": "character.adventuring-party",
  "location": "location.krezk",
  "object": "object.settlement-gates",
  "scene_type": "threshold",
  "prominence": "moderate",
  "pass_threshold": 0.85,
  "preconditions": [
    "The party is travelling toward the walled village of Krezk in northern Barovia"
  ],
  "world_change": [
    {
      "id": "krezk-entered",
      "description": "The party is inside the walled village of Krezk and has access to the Abbey of Saint Markovia on the hill above"
    }
  ],
  "secondary_characters": [
    "character.dmitri-krezkov"
  ],
  "character_state": {
    "emotional": "hopeful",
    "expectation": "The party expects a walled village to offer at least basic shelter and safety from the dangers of the Svalich Woods",
    "fear": "That the gates will stay shut \u2014 that even in Barovia, hospitality has limits the party cannot overcome"
  },
  "character_state_after": {
    "emotional": "relieved",
    "shift": "The party has passed their first test of persuasion in Krezk; they know entry was earned, not given, and that the Burgomaster's trust is conditional"
  },
  "expected_outcomes": [
    {
      "id": "scene.krezk-arrival/o1",
      "outcome": "The party has gained entry to Krezk and the gate is open behind them"
    },
    {
      "id": "scene.krezk-arrival/o2",
      "outcome": "Dmitri Krezkov knows who the party is and has extended conditional trust; breaking that trust will close Krezk to them permanently"
    },
    {
      "id": "scene.krezk-arrival/o3",
      "outcome": "If the party forced entry or deceived the Burgomaster, the villagers treat them with hostility that will complicate every subsequent interaction here"
    }
  ],
  "connections": {
    "follows_from": [
      "scene.departure-to-vallaki"
    ],
    "leads_to": [
      "scene.meeting-the-abbot"
    ],
    "contrasts_with": [],
    "rules_in_effect": [
      "rule.mists-imprisonment"
    ]
  },
  "tags": [
    "curse-of-strahd",
    "krezk",
    "threshold",
    "social"
  ]
}
```

# Scene: Arrival at Krezk

## Setup

The road to Krezk climbs from the valley floor through a grey corridor of firs, the mists pressing in from both sides. After hours of travel through the Svalich Woods, the high stone wall emerges from the tree line like a promise — crude fieldstone, thick and weathered, but undeniably intact. A heavy gate of iron-bound timber blocks the only entrance. Figures move along the rampart. The party is watched long before they reach the gate.

## The Interaction

Burgomaster Dmitri Krezkov appears on the wall above the gate, a stocky man with a face carved by grief and long winters. He does not open the gate. He does not call down a welcome. He calls down a condition: Krezk takes no strangers without reason. The party must give him one.

The reasons he will accept are narrow. He has heard too many promises from travellers who brought trouble with them. But there are needs he cannot meet alone — wine has not come from the Wizard of Wines in weeks, and the lack of it is felt. If the party can promise to investigate the winery and see the shipments restored, Dmitri will open the gate. Alternatively, a letter of introduction from a trusted name in Vallaki, or visible evidence that the party has already done harm to Strahd's servants, may be enough.

He is not cruel, but he is cautious in the way only a man who has buried too many children can be. He is the last line between his village and everything outside it. He will not be rushed.

If the party's argument is persuasive — or if they produce the right credential — Dmitri gives a short nod to someone below. The bar lifts. The gate swings in. The village of Krezk opens before the party: small, cold, quiet, and carrying the particular sorrow of a place that has grown used to waiting for rescue that never comes.

## Expected Outcomes

- **Severity: blocking** — The party has gained entry to Krezk and the gate is open behind them
- **Severity: blocking** — Dmitri Krezkov knows who the party is and has extended conditional trust; breaking that trust will close Krezk to them permanently
- **Severity: warning** — If the party forced entry or deceived the Burgomaster, the villagers treat them with hostility that will complicate every subsequent interaction here

## When It Goes Wrong

If the party cannot meet Dmitri's conditions and attempts to force the gate, the village bells ring and the rampart fills with archers. Krezk is small but it has survived by being hard. The party may retreat into the woods, but they will find that the road to the Abbey now requires going through the village, and the gate will not open again without a significant change in circumstances.

If the party claims to have already solved the winery problem when they have not, Dmitri will learn the truth within days. When he does, the gate will close again — and the Burgomaster's conditional goodwill will harden into permanent suspicion.

## World Change

The party's entry into Krezk is a threshold crossed. The walled village was inaccessible before this scene; it is accessible now. The Abbey of Saint Markovia on the hill above Krezk — and everything it contains — is no longer blocked by the gate and the Burgomaster's doubt. The party has passed from the road into the community, and community in Barovia carries obligations.

## Connections

Follows from: `scene.departure-to-vallaki`

Leads to: `scene.meeting-the-abbot` (the Abbey is the reason most outsiders want to enter Krezk at all)

Objects involved: `object.refuge-sought` (the village wall and gate as the literal barrier to safety)

Rules in effect: `rule.mists-imprisonment` (the party cannot simply go around — Barovia's geography funnels them toward specific gates and guardians)
