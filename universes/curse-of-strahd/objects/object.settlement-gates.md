```json
{
  "id": "object.settlement-gates",
  "type": "object",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "tags": ["curse-of-strahd", "settlement", "social"],
  "outcomes": {
    "gates-opened": "The settlement has admitted the party; they have access to everything inside the walls",
    "gates-refused": "The settlement has denied entry; the party must find another approach or prove their value",
    "conditional-entry": "Entry is permitted under stated conditions; the party's standing within the settlement is provisional"
  },
  "connections": {
    "scenes": [
      "scene.krezk-arrival"
    ],
    "rules": ["rule.eternal-curse"]
  }
}
```

# Object: Settlement Gates

## What This Does

In Barovia, every walled settlement is a negotiation. The walls and gates of Krezk, Vallaki, and other defended locations are not merely architecture — they are the physical expression of a community's decision about who it will trust and who it will turn away. Burgomaster and guard captain alike have learned that strangers bring trouble. The gates are the mechanism by which that judgment is applied.

"Settlement gates" represents the admission process: the challenge at the gate, the credential check, the negotiation of terms, and the ultimate decision to open or hold. Characters interact with this object by presenting their case — offering credentials, invoking shared enemies, describing useful skills, or appealing to the settlement's specific needs.

The gate is also a threshold in the narrative sense. Entry means accepting the settlement's social contract: its laws, its politics, its obligations. Once inside, the party is subject to whatever rules govern this particular human community.

## What It Does Not Do

The gates do not guarantee ongoing acceptance. Being admitted once does not prevent future expulsion. This object governs the threshold crossing, not the ongoing relationship — that is managed by the settlement's civic order and its leaders.

## What It Depends On

The party must have some credential, story, or value proposition the gatekeepers find credible. A settlement under desperate need (the Wizard of Wines has not delivered wine; the bones of the saint have gone missing) provides more leverage for a competent party than a settlement that has everything it needs.

## Connections

```json
{
  "scenes": ["scene.krezk-arrival"],
  "rules": ["rule.eternal-curse"]
}
```
