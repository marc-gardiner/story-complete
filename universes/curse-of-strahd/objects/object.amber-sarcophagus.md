```json
{
  "id": "object.amber-sarcophagus",
  "type": "object",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "outcomes": {
    "gift-accepted": "The character gains a dark power and acquires a corruption that worsens over time",
    "gift-refused": "The character steps away without power or corruption",
    "knowledge-gained": "The character has learned the identity and history of the vestige without accepting its gift"
  },
  "tags": ["curse-of-strahd", "amber-temple", "dark-gift"]
}
```

# Object: Amber Sarcophagus

## What This Does

The Amber Temple, deep in the mountains above Barovia, is a vault built by ancient wizards to imprison fragments of evil godhood — vestiges, entities that were never quite gods and never quite destroyed. Each vestige is sealed inside an amber sarcophagus: a translucent golden tomb roughly the size and shape of a coffin, warm to the touch and faintly humming with contained power. The amber is not stone — it is something older and stranger.

When a character presses their hand against the amber surface, the vestige inside makes contact. It offers a dark gift: a real power, something tangible and immediately useful, drawn from the vestige's nature. The price is corruption. Accepting a gift from the Vampyr vestige, for instance, brings the character a step closer to the undead condition Strahd embodies. Each gift accepted leaves a mark that worsens if additional gifts are taken.

A character can also simply study the sarcophagus without touching it, learning something of the vestige's nature from inscriptions and the general wrongness radiating from the amber — this is the `knowledge-gained` outcome, achieved at no cost.

## What It Does Not Do

The amber sarcophagus does not compel contact. A character can walk through the Amber Temple and touch nothing. The vestiges cannot reach through the amber to force interaction. The gifts are not reversible without significant cost — accepting and then renouncing a dark gift is possible, but the mark does not fully fade.

## What It Depends On

The character must have accessed the Amber Temple. The sarcophagi are not portable.

## Connections

```json
{
  "scenes": [],
  "rules": ["rule.dark-powers-corruption"],
  "depends_on": []
}
```
