```json
{
  "id": "story.death-house",
  "type": "story",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "tags": ["curse-of-strahd", "death-house", "introduction"],
  "story_type": "onboarding",
  "character": "character.adventuring-party",
  "scenes": [
    "scene.death-house-entry",
    "scene.death-house-attic",
    "scene.death-house-escape"
  ],
  "entry_conditions": [
    { "condition": "The party has entered the village of Barovia" }
  ],
  "world_effects": [
    "The party has survived Death House and understands the depth of Barovia's evil at a visceral level",
    "The cult of Strahd's history in the village is known to the party"
  ],
  "connections": {
    "follows_from": ["story.arrival-in-barovia"],
    "leads_to": ["story.arrival-in-barovia"],
    "contrasts_with": [],
    "foreshadows": ["story.assault-on-castle-ravenloft"]
  },
  "emotional_arc": [
    { "scene": "scene.death-house-entry", "beat": "The party enters what appears to be a house in need of rescue and quickly realizes the house is the danger — curiosity curdles into dread as the building reveals its nature one room at a time" },
    { "scene": "scene.death-house-attic", "beat": "The discovery of what the cult did to its own children forces the party to reckon with complicity — they have been moving deeper into this place freely, and the horror is that they chose to" },
    { "scene": "scene.death-house-escape", "beat": "Survival is not triumphant here — it is hollow; the party exits knowing that Barovia does this to people, that it has been doing it long before they arrived, and that they are not special for having gotten out" }
  ]
}
```

# Story: Death House

Before the party can face a vampire lord, they must survive a house. Death House — the old Durst family estate — draws newcomers to Barovia in like a trap, promising answers in its shadowed rooms and delivering instead a complete education in what this land does to hope. The cult that once worshipped Strahd in its basement is gone, but the house remembers. The party emerges having confronted ghosts, a monstrous shrine, and the remains of two children who never made it out. They leave knowing exactly what kind of world they are in.

## Scenes

1. `scene.death-house-entry` — The party is drawn into the Durst estate and begins exploring its increasingly dangerous rooms
2. `scene.death-house-attic` — The party discovers the tragic fate of Rose and Thorn and the cult's true history
3. `scene.death-house-escape` — The house animates fully against the party and they must fight their way out

## What This Story Is About

Complicity and consequence. Death House is a machine for turning curious strangers into people who have done something they cannot undo. The party enters because children asked them to. They descend because the architecture invites it. By the time they understand what they have walked into, they are already implicated — they have disturbed the dead, they have seen the altar, they have made choices that cost them. Surviving the house is not vindication. It is simply departure.

## Why It Matters

Death House is Barovia in miniature. It shows the party — before they have met Strahd, before they have any plan — that this land has a history of consuming people with good intentions. Everything they will face in the campaign proper is already present here in compressed form: corruption, fanaticism, innocence sacrificed, and a dark power that was worshipped rather than opposed. The party cannot say they were not warned.

## Connections

Interleaved with `story.arrival-in-barovia` — Death House can be entered before or after meeting Ireena; the two stories occupy the same phase and feed into each other.

Foreshadows: `story.assault-on-castle-ravenloft` (the castle, like Death House, is a building that wants to kill them — the architectural horror is the same at larger scale)
