```json
{
  "id": "scene.entering-svalich-woods",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "primary_character": "character.adventuring-party",
  "location": "location.svalich-woods",
  "object": "object.barovia-roads",
  "scene_type": "threshold",
  "prominence": "major",
  "pass_threshold": 1.0,
  "preconditions": [
    {
      "condition": "The party has been traveling through normal mortal lands"
    },
    {
      "condition": "The party approaches the Svalich Woods"
    }
  ],
  "world_change": [
    {
      "id": "barovia-entered",
      "description": "The party has crossed the Svalich Woods threshold and entered the cursed realm of Barovia"
    },
    {
      "id": "escape-impossible",
      "description": "Any attempt to return through the woods results in the party circling back into Barovia"
    }
  ],
  "tags": [
    "curse-of-strahd",
    "arrival",
    "crossing-threshold"
  ],
  "expected_outcomes": [
    {
      "id": "scene.entering-svalich-woods/o1",
      "outcome": "The party realizes they have entered a cursed place and that the normal rules do not apply here"
    },
    {
      "id": "scene.entering-svalich-woods/o2",
      "outcome": "The party's attempts to retrace their steps or leave the woods fail; the fog turns them around and deposits them back deeper within the mist"
    },
    {
      "id": "scene.entering-svalich-woods/o3",
      "outcome": "The party experiences the cold dread that will become familiar in Barovia; this is the first taste of the curse's oppressive presence"
    }
  ],
  "connections": {
    "follows_from": [],
    "leads_to": [
      "scene.village-of-barovia-arrival"
    ],
    "rules_in_effect": [
      "rule.eternal-curse",
      "rule.curse-boundary",
      "rule.darkness-eternal"
    ]
  },
  "character_state": {
    "emotional": "curious",
    "expectation": "The party expects the woods to be an ordinary wild forest — strange perhaps, but passable and reversible",
    "fear": "That something about this place is deeply wrong and they may have stepped into a trap"
  },
  "character_state_after": {
    "emotional": "overwhelmed",
    "shift": "The party carries the visceral understanding that they cannot go back — the world they knew is no longer accessible from here"
  }
}
```

# Scene: Entering Svalich Woods

## Setup

The party has heard rumors of lands beyond the Svalich Woods—a region of shadow and mystery. Some claim it is simply wild forest. Others whisper that the woods are cursed, that travelers enter them and are never heard from again. The party may have come seeking adventure, fleeing enemies, or following a strange compulsion they cannot explain. As they approach the tree line, the air grows cold and still. The afternoon sun, which had been high above, seems to dim when they look toward the woods.

## The Interaction

The woods do not announce themselves with fanfare. The party steps between the first trees and the world changes. The light becomes gray and sourceless. The fog—thin at first, barely more than mist—grows thicker with each step. Sounds become muffled. The familiar sounds of normal wilderness (birds, insects) give way to an eerie quiet broken only by the party's own footsteps and breathing. They walk for what feels like hours, but the sun neither rises nor sets. The landmarks they pass seem familiar yet also strange, as though they're walking in circles, yet somehow always moving deeper into the mist.

Then, suddenly, a sound: a child crying. Or is it a bird? The party's instincts scream that something is wrong, that they are being drawn somewhere against their will.

## Expected Outcomes

- **Severity: blocking** — The party realizes they have entered a cursed place and that the normal rules do not apply here
- **Severity: blocking** — The party's attempts to retrace their steps or leave the woods fail; the fog turns them around and deposits them back deeper within the mist
- **Severity: warning** — The party experiences the cold dread that will become familiar in Barovia; this is the first taste of the curse's oppressive presence

## When It Goes Wrong

If the party fights the curse—if they cast spells to dispel the fog, if they mark trees to track their path, if they rage against the strangeness—the woods simply... adjust. Spells dissipate. Marked trees become unmarked. The path becomes more impossible, not less. The fog grows thicker. For every hour spent fighting the woods, the party loses one resource (food, water, spell slot, temporary hit points). The only way to stop losing resources is to stop fighting and accept that forward is the only direction.

## World Change

The party has entered Barovia. The curse that binds Strahd to this realm now binds them as well—not as prisoners, but as participants in a game they did not choose. Any attempt to backtrack through the Svalich Woods will result in the party re-emerging in Barovia, typically closer to the Village of Barovia than where they entered.

The rule `rule.eternal-curse` now applies to the party. They cannot leave except by confronting Strahd directly or breaking the curse from within.

## Connections

Follows from: None — this is the entry point

Leads to: `scene.village-of-barovia-arrival` (the party emerges from the woods into the village)

Rules in effect: `rule.eternal-curse` (no escape), `rule.darkness-eternal` (perpetual gloom)
