```json
{
  "id": "scene.heart-of-sorrow-confrontation",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "primary_character": "character.adventuring-party",
  "location": "location.castle-ravenloft",
  "object": "object.heart-of-sorrow",
  "scene_type": "adversarial",
  "prominence": "major",
  "pass_threshold": 1.0,
  "preconditions": [
    {
      "source": "scene.navigating-the-castle",
      "outcome": "strahd-engaged"
    }
  ],
  "world_change": [
    {
      "id": "heart-of-sorrow-destroyed",
      "description": "The Heart of Sorrow has been destroyed; Strahd is now vulnerable to permanent defeat inside Castle Ravenloft"
    }
  ],
  "tags": [
    "curse-of-strahd",
    "climax",
    "assault",
    "strahd-mechanic"
  ],
  "expected_outcomes": [
    {
      "id": "scene.heart-of-sorrow-confrontation/o1",
      "outcome": "The Heart of Sorrow is destroyed; Strahd can now be permanently reduced to 0 HP inside the castle"
    },
    {
      "id": "scene.heart-of-sorrow-confrontation/o2",
      "outcome": "The party has proven they understand the castle's mechanics — this knowledge changes how they approach the confrontation with Strahd"
    },
    {
      "id": "scene.heart-of-sorrow-confrontation/o3",
      "outcome": "The destruction of the Heart is felt by Strahd — it does not weaken him immediately, but he knows it is gone, and the party will see the first genuine shift in his composure"
    }
  ],
  "connections": {
    "follows_from": [
      "scene.navigating-the-castle"
    ],
    "leads_to": [
      "scene.confronting-strahd"
    ],
    "rules_in_effect": [
      "rule.strahd-dominion"
    ]
  },
  "character_state": {
    "emotional": "determined",
    "expectation": "The party has fought through the castle's defenses and now climbs toward the highest tower — they are looking for the source of Strahd's apparent invulnerability, because something has been absorbing what should have been killing blows",
    "fear": "That they will destroy the Heart and it will not matter — that even without it, Strahd is simply beyond them"
  },
  "character_state_after": {
    "emotional": "resolute",
    "shift": "Destroying the Heart of Sorrow is a mechanical victory but also a conceptual one: the party has stripped Strahd of his home-field protection and proven they can reach him. They are no longer fighting on his terms entirely."
  }
}
```

# Scene: The Heart of Sorrow

## Setup

Somewhere during the battle through Castle Ravenloft's corridors, the party notices something wrong: Strahd has been absorbing damage that should have felled him. The Sunsword connects. The holy symbol channels light directly into him. He shrugs it off, not through magic they can counter, but through something else — something pulsing, somewhere above them. A massive, rhythmic thrum in the walls. As the party climbs toward the upper spires, the vibration grows stronger. In area K20 — the highest accessible peak of the castle — the source becomes visible: a heart the size of a carriage, crystal and black, suspended in the air above the battlements, pulsing in synchrony with Strahd's heartbeat below.

## The Interaction

The Heart of Sorrow has 50 HP. It has no resistances and no attacks of its own. It is not defended by intelligence — it is defended by location. Reaching it requires navigating the castle's uppermost spire under active assault from Strahd's servants. The climb is the encounter; the Heart itself is the objective.

The party has limited time. The Heart resets to 50 HP at each dawn. If they cannot destroy it before dawn, they lose what damage they have dealt to it and must climb again. Strahd knows they are there — the castle communicates his domain to him — and will send servants to intercept.

Destroying the Heart severs Strahd's absorption mechanic. Nothing else changes: he remains a vampire lord of immense power, wizard, and master of Castle Ravenloft. But he is now mortal in the way that things which can die are mortal. The final confrontation becomes possible.

## Expected Outcomes

- **Severity: blocking** — The Heart of Sorrow is destroyed; Strahd can now be permanently reduced to 0 HP inside the castle
- **Severity: blocking** — The party has proven they understand the castle's mechanics — this knowledge changes how they approach the confrontation with Strahd
- **Severity: warning** — The destruction of the Heart is felt by Strahd — it does not weaken him immediately, but he knows it is gone, and the party will see the first genuine shift in his composure

## When It Goes Wrong

If the party cannot reach the Heart before dawn resets it, they face the same climb again with Strahd now fully aware of their route and strategy. The servants will be more prepared. The architectural obstruction will have shifted.

If the party attempts the confrontation with Strahd while the Heart still stands, damage dealt within the castle is absorbed: Strahd regenerates 50 HP of damage per encounter until the Heart is destroyed. An unaware party will find him apparently unkillable and may exhaust their resources before understanding why.

If a member of the party attempts to touch or commune with the Heart before destroying it, they experience a flash of Strahd's interiority — centuries of isolation, obsession, pride, and grief, unfiltered — which functions as a Constitution saving throw against psychic damage.

## World Change

The Heart of Sorrow is destroyed. Strahd cannot absorb damage through it. The condition `condition.heart-of-sorrow-destroyed` is now true. The final confrontation can be resolved with Strahd's permanent destruction.

## Connections

Follows from: `scene.navigating-the-castle` — the party has penetrated deep enough into the castle to reach the upper spires.

Leads to: `scene.confronting-strahd` — with the Heart destroyed, the final battle can be resolved.

Object involved: `object.heart-of-sorrow` — the crystal heart is the primary object of this scene; its destruction is the pass condition.

Rules in effect: `rule.strahd-dominion` — Strahd's mastery of the castle governs the servant encounters and the architectural obstruction during the climb.
