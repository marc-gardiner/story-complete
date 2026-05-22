```json
{
  "id": "object.dragon-skull",
  "type": "object",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "tags": ["curse-of-strahd", "castle-ravenloft", "argynvost", "artifact"],
  "outcomes": {
    "skull-retrieved": "Argynvost's skull is in the party's possession and can be returned to Argynvostholt",
    "skull-lost": "The retrieval was interrupted and the skull remains in Strahd's trophy hall; the dragon's beacon cannot be lit",
    "strahd-alerted": "Strahd is aware the party has taken from his collection; his attention is now specifically on their presence in the castle"
  },
  "connections": {
    "scenes": [
      "scene.dragon-skull-quest"
    ],
    "rules": ["rule.strahd-dominion"]
  }
}
```

# Object: Argynvost's Skull

## What This Does

Centuries ago, Strahd defeated the Order of the Silver Dragon in battle. Their leader, Argynvost — a silver dragon of immense power and age — died in that fight. Strahd kept the skull as a trophy, displayed prominently in one of Castle Ravenloft's halls: a declaration of victory, a permanent insult to the Order's memory, and evidence of what he has overcome.

The skull is enormous — the cranium of a creature thirty feet from nose to tail, cleaned to white and mounted on a stone plinth. Its presence in the castle is not incidental. It is curation. Strahd is a man who understands that conquest is not complete until it is witnessed.

For the party, the skull is the key to a side quest with real strategic value. Vladimir Horngaard and the ghostly knights of Argynvostholt are trapped in a cursed vigil because the dragon's beacon has never been lit — and the beacon cannot be lit while the skull is absent. Returning the skull ends the vigil, releases the Order's knights from their torment, and potentially provides an additional spiritual weapon against Strahd.

## What It Does Not Do

The skull provides no direct combat advantage. It is heavy, awkward to move, and a liability during any fight in the castle. The value is entirely downstream: what lighting Argynvost's beacon accomplishes, not what the skull itself does.

## What It Depends On

Entry to Castle Ravenloft (`scene.entering-castle-ravenloft`) is required. The party must navigate the castle's interior before they can encounter the trophy hall.

## Connections

```json
{
  "scenes": ["scene.dragon-skull-quest"],
  "rules": ["rule.strahd-dominion"]
}
```
