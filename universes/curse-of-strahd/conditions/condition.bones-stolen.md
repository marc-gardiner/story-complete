```json
{
  "id": "condition.bones-stolen",
  "type": "condition",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "assertion": "The bones of Saint Andral have been removed from St. Andral's Church, destroying its consecrated sanctuary status.",
  "satisfied_by": ["scene.bones-of-st-andral-stolen"],
  "tags": ["curse-of-strahd", "vallaki", "st-andrals-church"]
}
```

# Condition: Bones Stolen

## What This State Means

The niche beneath St. Andral's altar is empty. Milivoj the gravedigger has taken the bones, likely having been told they were valuable — which they are, though not in any sense he understood when he agreed to take them. The church looks the same as it always has. Father Lucian may not yet know what has happened. The pews are full on Sunday. The candles burn. But the invisible protection is gone.

This condition represents a hidden vulnerability that becomes a catastrophe the moment Strahd or his servants choose to exploit it. While `condition.bones-stolen` is true and `condition.bones-returned` is not, St. Andral's Church is not a sanctuary. Vampire spawn can walk through the doors. Ireena, if she is sheltering here, is no longer safe. The priest and his congregation are exposed without knowing it.

## How It Is Reached

Milivoj takes the bones under instruction — from Vasili von Holtz, who is Strahd in disguise, working through proxies to quietly remove Vallaki's last consecrated space. The bones are delivered to the local coffin-maker, Henrik van der Voort, who stores them in his workshop. The scenes that produce this condition have not yet been authored; they describe the theft, the delivery, and the moment the church's protection fails.

## How It Is Broken

This condition is broken by `condition.bones-returned` — the physical restoration of the bones to their niche. Until that happens, the church remains compromised regardless of any other actions taken. No amount of prayer, holy water, or divine intervention substitutes for the specific relic that consecrates this specific building.

## Connections

```json
{
  "satisfied_by": [],
  "violated_by": [],
  "required_by": []
}
```
