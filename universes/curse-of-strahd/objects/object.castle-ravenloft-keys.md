```json
{
  "id": "object.castle-ravenloft-keys",
  "type": "object",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "outcomes": {
    "gate-unlocked": "The party has a means of entering Castle Ravenloft through the front gate without forcing entry",
    "passages-known": "The party has learned the castle's hidden passages and servant routes, allowing navigation without Strahd's awareness",
    "throne-room-reached": "The party has successfully navigated to the throne room and can confront Strahd in his seat of power"
  },
  "tags": ["curse-of-strahd", "castle-ravenloft", "navigation"]
}
```

# Object: Castle Ravenloft Keys

## What This Does

Castle Ravenloft is not a single door. It is a labyrinth: a structure that has grown across centuries of a vampire lord's obsession, full of towers, dungeons, servant passages, magical elevators, gargoyle-guarded ramparts, and rooms that seem to shift when no one is watching. Navigating it is a problem in itself, distinct from surviving whatever is inside.

"Castle Ravenloft Keys" is the collective name for the various means of entry and navigation within the castle. These include: the main gate key that Strahd's invitation effectively supplies; knowledge of the castle's elevator mechanism, an arcane device in the entry that travels between floors; awareness of the secret passages used by servants and the undead garrison; and the map of the castle's general layout, which can be partially reconstructed from the Tome of Strahd, from prisoner testimony, or from careful exploration.

None of these is a single object. Together they determine what the party can access and whether Strahd is aware of their movements. A party that enters through the front gate on Strahd's invitation will be observed from the moment they arrive. A party that enters through a servant's passage in the middle of the night has the advantage of surprise — for however long that lasts.

Reaching the throne room is the culminating navigation challenge. Strahd chooses the ground for his final encounter when he can. A party that knows the castle's layout can deny him that choice.

## What It Does Not Do

These keys do not neutralize the castle's denizens, disable traps, or provide any combat advantage. They are positional intelligence. Knowing how to reach the throne room does not make the journey there survivable — it simply means the party can plan the route.

## What It Depends On

Access to Strahd's invitation (for the front gate), or prior exploration and information-gathering from other sources, is required to reach the `gate-unlocked` or `passages-known` outcomes.

## Connections

```json
{
  "scenes": [],
  "rules": [],
  "depends_on": ["object.strahd-invitation", "object.castle-domain"]
}
```
