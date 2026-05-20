```json
{
  "id": "object.silver-weapons",
  "type": "object",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "outcomes": {
    "equipped": "A character bears a silver weapon and can harm lycanthropes, bypassing their regenerative resistance",
    "depleted": "The silver coating has worn away after sustained use and the weapon no longer bypasses lycanthrope resistance",
    "crafted": "New silver weapons have been forged from raw silver materials, adding to the party's supply"
  },
  "tags": ["curse-of-strahd", "werewolf", "combat"]
}
```

# Object: Silver Weapons

## What This Does

Barovia's werewolf pack, led by the brutal Kiril Stoyanovich, is a persistent threat on the roads and forests of the land. Standard iron and steel do not penetrate their resistance — wounds close as fast as they open. Silver is the exception. A blade coated or alloyed with silver disrupts the lycanthrope's regeneration and allows the party to inflict real damage.

Silver weapons are rare in Barovia. The economy of the land does not produce them in quantity. A few can be found in the hands of experienced hunters, at the bottom of treasure caches, or — if the party is resourceful — forged from raw silver acquired through trade or scavenging. The local blacksmith in Vallaki or Krezk may be willing to silver a weapon if the party provides the raw material.

The coating is not permanent. Sustained combat wears silver away over time. A silver weapon used heavily across multiple encounters will eventually lose its effectiveness. The party must manage this resource carefully — silver ammunition, silver-coated blades, and the raw materials to make more are all worth tracking.

## What It Does Not Do

Silver weapons have no special properties against undead, fiends, or other creature types in this context. They do not deal extra damage to Strahd or his vampire spawn — radiant damage is required for that. They are specifically the answer to the lycanthrope problem, not a general-purpose magical solution.

## What It Depends On

Raw silver must exist or be available for purchase or discovery. The crafted outcome requires access to a working smithy and a silversmith or skilled blacksmith.

## Connections

```json
{
  "scenes": [],
  "rules": ["rule.werewolf-curse-transmission"],
  "depends_on": []
}
```
