```json
{
  "id": "object.abbey-sanctuary",
  "type": "object",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "tags": ["curse-of-strahd", "krezk", "sanctuary", "abbey"],
  "outcomes": {
    "sanctuary-offered": "The Abbot has offered the party shelter and protection within the Abbey, subject to conditions not yet fully disclosed",
    "abbot-nature-revealed": "The party understands that the Abbot is a deva — an angelic being — whose long isolation in Barovia has corrupted his judgment",
    "vasilka-commission-known": "The party knows the Abbot is building a flesh golem bride for Strahd and what he expects in return",
    "sanctuary-accepted": "The party has accepted the Abbot's terms; the Abbey is a base of operations and the Abbot is a conditional ally"
  },
  "connections": {
    "scenes": [
      "scene.meeting-the-abbot",
      "scene.vasilka-revealed",
      "scene.abbot-bargain-concluded"
    ],
    "rules": ["rule.eternal-curse"]
  }
}
```

# Object: The Abbey as Sanctuary

## What This Does

The Abbey of Saint Markovia sits on the hill above Krezk, visible from the village below. Its walls are intact, its interior organized and maintained. By Barovian standards, it represents genuine shelter — warm, defensible, apparently blessed. The Abbot who runs it receives visitors. He is courteous, articulate, and disturbingly willing to help.

"The Abbey as sanctuary" is the interactive capability the party engages at Krezk. It represents the Abbey's offer of refuge, the negotiation of terms with the Abbot, and the gradual revelation that the sanctuary is real but its price is complicated. The Abbot can provide protection, healing, and information. He can also make demands.

The Abbey's promise of sanctuary is genuine in the narrow sense: the Abbot will shelter the party and means them no immediate harm. But the Abbot's judgment has been warped by centuries of isolation in Barovia. What he considers reasonable exchange for his hospitality reflects that corruption. The party discovers this gradually, as each scene at the Abbey reveals more of what the Abbot is building and why.

## What It Does Not Do

The Abbey does not provide unconditional safety. The Abbot's offer comes with conditions, and the conditions become clearer and more troubling over time. Accepting the Abbey as sanctuary means accepting a relationship with the Abbot, and that relationship has a moral weight that does not resolve cleanly.

## What It Depends On

Entry to Krezk (`scene.krezk-arrival`) is the prerequisite — the Abbey is only accessible through the village. The Abbot's offer cannot be engaged without first passing through the settlement's gates.

## Connections

```json
{
  "scenes": [
    "scene.meeting-the-abbot",
    "scene.vasilka-revealed",
    "scene.abbot-bargain-concluded"
  ],
  "rules": ["rule.eternal-curse"]
}
```
