```json
{
  "id": "scene.locating-holy-symbol",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "primary_character": "character.adventuring-party",
  "location": "location.barovia-realm",
  "object": "object.holy-symbol-of-ravenkind",
  "scene_type": "threshold",
  "prominence": "major",
  "pass_threshold": 1.0,
  "preconditions": [
    {
      "source": "condition.holy-symbol-location-known",
      "outcome": "holy-symbol-location-known"
    }
  ],
  "world_change": [
    {
      "id": "holy-symbol-acquired",
      "description": "The party has located and obtained the holy symbol of Ravenloft"
    }
  ],
  "tags": [
    "curse-of-strahd",
    "artifacts",
    "holy-symbol"
  ],
  "expected_outcomes": [
    {
      "id": "scene.locating-holy-symbol/o1",
      "outcome": "The party has obtained the holy symbol of Ravenloft"
    },
    {
      "id": "scene.locating-holy-symbol/o2",
      "outcome": "The party has faced one of the three trials necessary for victory"
    }
  ],
  "connections": {
    "follows_from": [
      "scene.tarokka-reading"
    ],
    "leads_to": [
      "scene.artifacts-assembled"
    ],
    "rules_in_effect": []
  },
  "character_state": {
    "emotional": "courageous",
    "expectation": "The party expects a guarded location and a fight — they have been told where to go and they are ready to take what must be taken",
    "fear": "That the sacred place will judge them unworthy, that holiness in this cursed land might have its own test they cannot pass"
  },
  "character_state_after": {
    "emotional": "proud",
    "shift": "Holding the holy symbol in a land where faith is a form of defiance gives the party something they have lacked — a tangible piece of resistance against Strahd's total dominion"
  }
}
```

# Scene: Locating the Holy Symbol

## Setup

The party travels to the location revealed by the Tarokka for the holy symbol. This location varies based on the reading—it may be the Abbey of Saint Markovia, a ruined chapel, a sacred tomb, or another holy place. The journey there tests the party's resolve. The location itself presents its own challenges: guardians (living or undead), puzzles, or trials that must be overcome.

## The Interaction

Upon arriving at the location, the party must overcome whatever stands between them and the symbol. This might be:
- A trial of faith or moral choice
- Combat against guardians
- Solving a puzzle or riddle
- Navigating a corrupted holy space
- Dealing with spirits or the undead

The symbol itself, when found, may be protected by magic or placed in a sacred location that demands respect.

## Expected Outcomes

- **Severity: blocking** — The party has obtained the holy symbol of Ravenloft
- **Severity: warning** — The party has faced one of the three trials necessary for victory

## When It Goes Wrong

If the party desecrates the holy place or fails the trial, the symbol may refuse to be taken or it may be cursed when acquired. It still functions, but its use comes with a cost.

## World Change

One-third of the necessary artifacts has been obtained. The party is one step closer to being ready to face Strahd.

## Connections

Follows from: `scene.interpreting-the-reading`

Leads to: `scene.artifacts-assembled` (once all artifacts are obtained)
