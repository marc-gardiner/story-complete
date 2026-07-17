```json
{
  "id": "scene.amber-temple-entry",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "primary_character": "character.adventuring-party",
  "location": "location.amber-temple",
  "object": "object.amber-sarcophagus",
  "scene_type": "threshold",
  "prominence": "major",
  "pass_threshold": 0.85,
  "preconditions": [
    {
      "source": "scene.kasimir-approaches-party",
      "outcome": "kasimir-alliance-offered"
    }
  ],
  "world_change": [
    {
      "id": "amber-temple-entered",
      "description": "The party is inside the Amber Temple and aware of the dark vestiges imprisoned in the amber sarcophagi"
    }
  ],
  "secondary_characters": [
    "character.kasimir-velikov"
  ],
  "character_state": {
    "emotional": "reverent",
    "expectation": "A temple means structure, purpose, knowledge — ancient and dangerous, but knowable",
    "fear": "That the Temple is not ancient and dormant but ancient and awake; that walking in was the first mistake"
  },
  "character_state_after": {
    "emotional": "unsettled",
    "shift": "The Temple is nothing like a place of worship in any tradition the party recognizes — it is a prison, and the prisoners are interested in them"
  },
  "expected_outcomes": [
    {
      "id": "scene.amber-temple-entry/o1",
      "outcome": "The party is inside the Amber Temple; condition.amber-temple-accessed is established"
    },
    {
      "id": "scene.amber-temple-entry/o2",
      "outcome": "The party understands that the sarcophagi contain imprisoned vestiges and that these vestiges can communicate through contact with the amber"
    },
    {
      "id": "scene.amber-temple-entry/o3",
      "outcome": "Any party member who touched a sarcophagus during entry is now in the vestiges' awareness; they will be addressed by name the next time they approach one"
    }
  ],
  "connections": {
    "follows_from": [
      "scene.kasimir-approaches-party"
    ],
    "leads_to": [
      "scene.amber-sarcophagus-temptation"
    ],
    "contrasts_with": [],
    "rules_in_effect": [
      "rule.dark-powers-corruption",
      "rule.darkness-eternal"
    ]
  },
  "tags": ["curse-of-strahd", "amber-temple", "dark-vestiges", "threshold", "kasimir", "amber-sarcophagus"]
}
```

# Scene: Entering the Amber Temple

## Setup

Tsolenka Pass is brutal — high altitude, ice, wind that has purpose — and surviving it takes everything the party brought. But the Temple at the end of it is the reason the pass exists. The structure emerges from the mountain face as though the mountain grew it deliberately: black stone, enormous, carved with figures that are not quite any recognizable symbol. The entrance is open. It has always been open. The things inside have never needed the door.

Kasimir stops at the threshold and breathes. He has been here before in his research, in his dreams, in the maps he memorized. This is the first time he has been here in body.

## The Interaction

The interior of the Amber Temple is vast and cold with a cold that has nothing to do with the mountain. The architecture is familiar in the general shape of a temple — columned halls, a central chamber, subsidiary rooms off the main axis — but the specific decorations are wrong. The reliefs on the walls depict things that are not gods and not beasts and not people, though they have features borrowed from all three. They seem to watch.

The amber sarcophagi are the defining element. They stand in the subsidiary rooms off the main hall — some as small as a standing human, others large enough to hold something of considerable size. The amber is not ornamental. It is a containing medium. The things inside the amber are not dead; they are held, and the amber is what holds them, and it is not absolute. Pressing one's hand against the surface of a sarcophagus produces a sensation — not a sound, not a vision, but something closer to a received thought. A suggestion. A question dressed as a gift.

Kasimir moves immediately toward the chamber he has been navigating toward in his mind for centuries. He is focused in the way of someone who is trying not to look at the things in the amber for fear that looking too long will change the shape of his purpose.

Guardians move in the deeper chambers — constructs of stone and arcane instruction, set to prevent the removal of the sarcophagi. They do not engage immediately; they have a particular protocol, and the first part of it is observation.

The party has entered the Temple. They can feel the presence of the vestiges — not as a sound or a sight but as an awareness of being assessed. The dark powers held in amber are patient, curious, and interested in visitors.

## Expected Outcomes

- **Severity: blocking** — The party is inside the Amber Temple; condition.amber-temple-accessed is established
- **Severity: blocking** — The party understands that the sarcophagi contain imprisoned vestiges and that these vestiges can communicate through contact with the amber
- **Severity: warning** — Any party member who touched a sarcophagus during entry is now in the vestiges' awareness; they will be addressed by name the next time they approach one

## When It Goes Wrong

If the party moves immediately and aggressively into the Temple's interior, they will trigger the stone constructs before Kasimir has reached his destination. Fighting in the Temple's corridors while the vestiges send thoughts toward every party member is disorienting — the ambient pressure of the imprisoned dark powers is a real presence in combat, and it will not improve the party's decision-making.

If a party member accepts a dark gift during entry — before they have assessed the Temple's full extent — they have paid a price for power without understanding the context of the purchase. The vestiges do not offer refunds.

## World Change

The Amber Temple is accessible. The vestiges are aware of the party. Kasimir is pursuing his goal. The party is now in a space where every decision they make will be observed by ancient dark powers who are very good at finding the purchase point in a human soul.

## Connections

Follows from: `scene.kasimir-approaches-party`

Leads to: `scene.amber-sarcophagus-temptation`

Objects involved: `object.amber-sarcophagus` (the defining physical feature of the Temple and the mechanism through which the vestiges operate)

Rules in effect: `rule.dark-powers-corruption` (the Amber Temple is the origin point of Strahd's corruption — the place where he made his pact; it is the source, not a consequence), `rule.darkness-eternal`
