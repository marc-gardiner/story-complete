```json
{
  "id": "condition.amber-temple-accessed",
  "type": "condition",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "assertion": "The adventuring party has entered the Amber Temple and is aware of the dark vestiges imprisoned within.",
  "satisfied_by": ["scene.amber-temple-entry"],
  "tags": ["curse-of-strahd", "amber-temple"]
}
```

# Condition: Amber Temple Accessed

## What This State Means

The party has found the Amber Temple in the mountains above Barovia, passed through its outer defenses, and entered its interior far enough to understand what the place is: a vault of imprisoned evil, sarcophagi of amber containing fragments of destroyed gods, tended by a lich who has long since forgotten why he was appointed guardian. They know the dark gifts are real. They know the temptation is genuine. They are inside the site of the most consequential decision in Strahd's history.

This condition gates several downstream scenes. A character cannot accept or refuse a dark gift from an amber sarcophagus without first having accessed the temple. The lich Exethanter — who knows more about Strahd's nature and the nature of the vestiges than anyone alive — cannot be consulted before the party reaches him. And Kasimir Velikov, the dusk elf who has been seeking the temple for decades, cannot complete his arc without the party's access to the inner chambers.

## How It Is Reached

The Amber Temple is in the mountains, reached by a road that climbs into elevations where the cold is killing and the wind does not stop. The road is guarded by a berserker patrol. The temple's outer halls are occupied by surviving arcanaloth servitors and the lich himself, who may or may not be hostile depending on how the party approaches the situation. The scenes that produce this condition have not yet been authored.

## How It Is Broken

This condition is informational and cannot be unlearned. Once the party knows the temple exists and what it contains, that knowledge is permanent. However, the active access — the ability to interact with the sarcophagi and the lich — can be lost if the party is expelled from the temple or if the lich becomes permanently hostile.

## Connections

```json
{
  "satisfied_by": [],
  "violated_by": [],
  "required_by": []
}
```
