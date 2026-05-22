```json
{
  "id": "object.village-settlement",
  "type": "object",
  "version": "1.1",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "tags": ["curse-of-strahd", "settlement", "social", "political"],
  "outcomes": {
    "settlement-trust-established": "The party is recognized as non-hostile actors within the settlement; residents will provide basic information and assistance",
    "settlement-anchor-secured": "The party has a faction or individual within the settlement who vouches for them and provides ongoing support",
    "settlement-hostile": "The party has alienated the settlement's authority; movement within is watched and assistance is withheld",
    "political-alignment-declared": "The party has signaled alignment with one of the settlement's internal factions; the alignment has social and political consequences"
  },
  "connections": {
    "scenes": [
      "scene.village-of-barovia-arrival",
      "scene.meeting-father-donavich",
      "scene.meeting-ireena-and-ismark",
      "scene.vallaki-arrival",
      "scene.vallaki-political-resolution",
      "scene.meeting-the-abbot",
      "scene.vasilka-revealed",
      "scene.abbot-bargain-concluded"
    ],
    "rules": ["rule.eternal-curse", "rule.vampire-uninvited-entry"]
  }
}
```

# Object: Settlement Civic Order

## What This Does

Every inhabited place in Barovia — village, walled town, abbey, or isolated farmstead — is governed by a social and civic system that predates the current crisis and has been warped by it. The people inside these walls have organized themselves: there is an authority figure, there is a social contract, there are informal hierarchies, and there are ways that outsiders can be accepted or rejected.

"Settlement civic order" is the interactive capability the party exercises when they engage with the institutional fabric of a Barovian settlement — not just a gate or a guard, but the whole organism of the place. This includes: navigating authority (the Baron, the Burgomaster, the Abbot), building trust with residents, identifying and engaging with factions, and making choices about political alignment that have lasting consequences inside those walls.

Interacting with a settlement's civic order is not a single event. It is a sustained engagement that runs across multiple scenes within the same location. Each scene advances or degrades the party's standing, reveals new dimensions of the settlement's internal politics, and potentially opens or closes narrative paths.

## What It Does Not Do

This object does not represent the physical walls and gates of a settlement — that is `object.settlement-gates`. It does not represent any specific resident of the settlement — those are character nodes. It represents the social and political infrastructure: the systems, factions, and norms that characters navigate.

## What It Depends On

Entry to the settlement is required. The civic order cannot be engaged from outside the walls.

## Connections

```json
{
  "scenes": [
    "scene.village-of-barovia-arrival",
    "scene.meeting-father-donavich",
    "scene.meeting-ireena-and-ismark",
    "scene.vallaki-arrival",
    "scene.vallaki-political-resolution",
    "scene.meeting-the-abbot",
    "scene.vasilka-revealed",
    "scene.abbot-bargain-concluded"
  ],
  "rules": ["rule.eternal-curse", "rule.vampire-uninvited-entry"]
}
```
