```json
{
  "id": "story.tarokka-reading",
  "type": "story",
  "version": "1.0",
  "status": "draft",
  "owned_by": "curse-of-strahd",
  "tags": ["curse-of-strahd", "tarokka", "world-state-setter"],
  "story_type": "investigation",
  "character": "character.returning-student",
  "scenes": [
    "scene.finding-madam-eva",
    "scene.tarokka-reading",
    "scene.interpreting-the-reading"
  ],
  "entry_conditions": [
    { "condition": "The party has been in Barovia long enough to learn that Strahd cannot be defeated by conventional means" },
    { "condition": "The party has heard whispers of Madam Eva and the Tarokka deck" }
  ],
  "world_effects": [
    "holy-symbol-location-known: The location of the holy symbol of Ravenloft has been revealed",
    "sunsword-location-known: The location of the Sunsword has been revealed",
    "tome-location-known: The location of the Tome of Strahd has been revealed",
    "key-ally-identified: The fated ally who will aid the party has been named",
    "The party now has a clear path to victory—seek the artifacts and the ally, then confront Strahd"
  ],
  "connections": {
    "follows_from": ["story.arrival-in-barovia"],
    "leads_to": ["story.gather-the-allies", "story.collect-the-artifacts"],
    "contrasts_with": [],
    "foreshadows": []
  }
}
```

# Story: The Tarokka Reading

The party seeks out Madam Eva, a Vistani fortune teller who has watched over Barovia for longer than anyone remembers. She reads the cards, and the cards reveal what must be done. This story is the pivot point of the campaign—it transforms the party from fugitives to seekers with a clear purpose.

## Scenes

1. `scene.finding-madam-eva` — The party locates the mysterious seer
2. `scene.tarokka-reading` — Madam Eva conducts the reading and the cards speak
3. `scene.interpreting-the-reading` — The party processes what they've learned and plans their next moves

## What This Story Is About

Destiny and agency. The Tarokka reading is not prophecy in the sense of futures that might change—it is revelation of truths that already exist. By consulting the cards, the party learns where to find the artifacts and who to trust. The reading gives them agency by providing information.

## Why It Matters

This is the world-state setter. Every subsequent story about gathering artifacts or allies depends on the outcomes of this story. The conditions produced here (artifact locations, ally identity) enable all future scenes.

## Connections

Follows from: `story.arrival-in-barovia` (the party must be established in the world first)

Leads to: `story.gather-the-allies` and `story.collect-the-artifacts` (the party now knows what to seek)

## World Effects

Produces the four Tarokka outcomes as typed preconditions:
- `condition.holy-symbol-location-known`
- `condition.sunsword-location-known`
- `condition.tome-location-known`
- `condition.key-ally-identified`
