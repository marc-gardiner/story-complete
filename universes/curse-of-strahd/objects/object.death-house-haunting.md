```json
{
  "id": "object.death-house-haunting",
  "type": "object",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "tags": ["curse-of-strahd", "death-house", "trap", "haunting"],
  "outcomes": {
    "trapped-inside": "The party has entered the Death House and the supernatural force prevents departure until the ritual is resolved",
    "shadow-demon-defeated": "The shadow demon in the basement has been destroyed and the house's compulsion is broken",
    "sacrificed-to-the-house": "A party member was sacrificed on the altar; the house accepted the offering and released the survivors",
    "party-escaped": "The party has fled the Death House before it collapses; they carry the experience and any items retrieved"
  },
  "connections": {
    "scenes": [
      "scene.death-house-entry",
      "scene.death-house-attic",
      "scene.death-house-escape"
    ],
    "rules": ["rule.eternal-curse", "rule.servants-of-strahd"]
  }
}
```

# Object: The Death House Haunting

## What This Does

The Death House is a three-story mansion at the edge of the Village of Barovia, inhabited by the ghosts of the Durst family and something worse in its basement. It is not simply a haunted house — it is a trap, and the trap is intelligent. Rose and Thorn, the ghost children, lead travelers toward it by design. Once inside, the supernatural compulsion intensifies with each floor descended: the house shows the party what it wants them to find, guides them toward the basement altar, and eventually makes clear what it requires.

The haunting is the interactive system the party engages across all three acts of the Death House experience: the curious upper floors, the increasingly disturbing middle floors, and the ritual basement. The house has rules. It rewards investigation and punishes resistance. The spirit of the house is not Strahd's — the Durst family's grief and the cult's older malice predate the vampire — but the effect is the same: characters in the Death House are not in control.

## What It Does Not Do

The Death House cannot be negotiated with directly. It does not respond to diplomacy, persuasion, or magical compulsion aimed at the building itself. Characters can engage with individual ghosts and spirits, but the haunting as a system operates according to rules the Durst cult laid down before Strahd ever arrived in Barovia.

## What It Depends On

Entry to the Death House is technically optional — the party can refuse the ghost children's invitation. But this object only becomes relevant once the party is inside.

## Connections

```json
{
  "scenes": [
    "scene.death-house-entry",
    "scene.death-house-attic",
    "scene.death-house-escape"
  ],
  "rules": ["rule.eternal-curse", "rule.servants-of-strahd"]
}
```
