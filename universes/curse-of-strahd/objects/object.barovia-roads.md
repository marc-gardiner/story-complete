```json
{
  "id": "object.barovia-roads",
  "type": "object",
  "version": "1.1",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "tags": ["curse-of-strahd", "travel", "traversal"],
  "outcomes": {
    "barovia-entered": "The party has crossed the Svalich Woods threshold and entered the cursed realm of Barovia",
    "escape-impossible": "Any attempt to retrace the path results in the party being turned around and returned deeper into Barovia",
    "destination-reached": "The party has successfully navigated from one location to another along Barovia's roads",
    "resources-depleted": "Extended travel or resistance to the curse has cost the party supplies, spell slots, or hit points"
  },
  "connections": {
    "scenes": [
      "scene.entering-svalich-woods",
      "scene.svalich-woods-exhausted"
    ],
    "rules": ["rule.curse-boundary", "rule.eternal-curse", "rule.darkness-eternal"]
  }
}
```

# Object: Barovia's Roads

## What This Does

The roads of Barovia are the veins of a dying body — they connect the realm's settlements, but the connections do not provide vitality, only exposure. Every road in Barovia is dangerous. The Svalich Woods press close on both sides. The mist filters light to gray. Sounds carry wrong. Travelers on the roads are visible, and Strahd's servants use the roads as hunting grounds.

More fundamentally: the roads are how entry into Barovia occurs. The Svalich Road through the woods is the threshold between the normal world and the cursed realm. Walking it in the wrong direction — inward — is the moment of no return. The road does not warn. It does not resist. It simply brings travelers deeper in.

Characters interact with Barovia's roads by traveling them. The distance between settlements is not long by normal reckoning — a few hours' walk at most between the Village of Barovia and Vallaki. But normal reckoning does not apply here. Random encounters happen on the roads. The mists disorient. A journey that should take an afternoon can take a day if the party is unlucky or inattentive.

## What It Does Not Do

The roads do not provide shelter, intelligence, or combat advantage. They are the medium of movement, not a resource that can be acquired or controlled. The party cannot "secure" a road — they can only traverse it.

## What It Depends On

Barovia's road network is the pre-existing infrastructure of the realm. It requires no setup. It simply exists, and travelers use it.

## Connections

```json
{
  "scenes": [
    "scene.entering-svalich-woods",
    "scene.svalich-woods-exhausted"
  ],
  "rules": ["rule.curse-boundary", "rule.eternal-curse", "rule.darkness-eternal"]
}
```
