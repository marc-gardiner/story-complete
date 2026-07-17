```json
{
  "id": "scene.premature-castle-assault",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "primary_character": "character.adventuring-party",
  "secondary_characters": ["character.strahd-von-zarovich"],
  "location": "location.castle-ravenloft",
  "object": "object.strahd-dominion",
  "scene_type": "adversarial",
  "prominence": "major",
  "pass_threshold": 1.0,
  "tags": ["curse-of-strahd", "climax", "adversarial"],
  "world_change": [
    {
      "id": "castle-assault-failed",
      "description": "The party's assault on Castle Ravenloft has failed; they were not prepared and have been repelled"
    },
    {
      "id": "party-scarred-by-defeat",
      "description": "The party has been wounded and demoralized by confronting Strahd before they were ready"
    }
  ],
  "preconditions": [
    { "source": "scene.approaching-castle-ravenloft", "outcome": "castle-approach-begun" }
  ],
  "expected_outcomes": [
    {
      "id": "scene.premature-castle-assault/o1",
      "outcome": "The party's assault has failed"
    },
    {
      "id": "scene.premature-castle-assault/o2",
      "outcome": "The party has been humbled and realizes they need more preparation"
    }
  ],
  "connections": {
    "follows_from": ["scene.approaching-castle-ravenloft"],
    "leads_to": ["scene.entering-castle-ravenloft"],
    "contrasts_with": ["scene.entering-castle-ravenloft"],
    "rules_in_effect": ["rule.strahd-dominion"]
  },
  "character_state": {
    "emotional": "aggressive",
    "expectation": "The party believes their momentum and willingness to fight is enough — that courage can substitute for preparation",
    "fear": "That hesitation is the only real enemy, that waiting any longer will cost more than going now"
  },
  "character_state_after": {
    "emotional": "sorrow",
    "shift": "Being repelled by the castle is not just a tactical setback — it is Strahd teaching them that he controls the terms of this confrontation, and that they have shown him exactly what they lack"
  }
}
```

# Scene: Premature Castle Assault

## Setup

The party reaches Castle Ravenloft before they have assembled all the artifacts. Confidence, impatience, or circumstance compels them to assault the castle. They breach the outer defenses and begin to penetrate deeper. Strahd, confident in his dominion, allows them to proceed—watching them struggle, testing them, before crushing them.

## The Interaction

Combat inside the castle against impossible odds. Strahd's dominion is in full effect. The party finds themselves outmatched, their spells unreliable, the castle itself opposed to their presence. They are pushed back, defeated, and ejected from the castle.

## Expected Outcomes

- **Severity: blocking** — The party's assault has failed
- **Severity: blocking** — The party has been humbled and realizes they need more preparation

## When It Goes Wrong (Recovery Path)

The party retreats to recover, gather remaining artifacts, and prepare for a second attempt. Strahd is amused by their failure and may be less careful next time.

## World Change

The party has demonstrated insufficient power. Strahd knows what they carry and what they lack. They must complete their preparation before attempting the assault again.

## Connections

Contrasts with: `scene.entering-castle-ravenloft` (where the party is fully prepared and can breach successfully)

Leads to: The party must backtrack and finish gathering artifacts before attempting again
