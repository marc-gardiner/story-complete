```json
{
  "id": "object.tarokka-deck",
  "type": "object",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "tags": ["curse-of-strahd", "artifact", "world-state-setter"],
  "outcomes": {
    "holy-symbol-location-known": "The location where the holy symbol of Ravenloft may be found has been revealed",
    "sunsword-location-known": "The location where the Sunsword rests has been revealed",
    "tome-location-known": "The location where the Tome of Strahd is hidden has been revealed",
    "key-ally-identified": "The Tarokka has named the fated ally who will aid the party"
  },
  "connections": {
    "scenes": ["scene.tarokka-reading"],
    "rules": []
  }
}
```

# Object: The Tarokka Deck

## What It Is

An ancient Vistani fortune-telling deck used by Madam Eva to read fate and destiny. Not mere cards, but a genuine conduit for magical insight. The deck reveals truths about the world—truths that are not fixed until the cards speak them.

## How It Works

The reading is performed through ritual: the seeker shuffles the deck while focusing on the question, then draws cards in sequence according to the Tarokka spread. Madam Eva interprets the cards, revealing locations and allies. Once spoken, these revelations become world-state facts—they do not determine what will be, but rather what already is and was always waiting to be discovered.

## What It Produces

Four named outcomes:
- **Holy Symbol Location** — Where the holy symbol of Ravenloft rests (location variable)
- **Sunsword Location** — Where the legendary Sunsword is hidden (location variable)
- **Tome Location** — Where Strahd's private journal is sealed away (location variable)
- **Key Ally** — Which NPC is fated to be the party's greatest ally against Strahd

## Connections

Scenes that use it: `scene.tarokka-reading`

Rules that govern it: None (Tarokka operates beyond normal rules)
