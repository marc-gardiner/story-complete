```json
{
  "id": "scene.artifact-lost-to-strahd",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "primary_character": "character.adventuring-party",
  "secondary_characters": ["character.strahd-von-zarovich"],
  "location": "location.barovia-realm",
  "object": "object.artifact-trinity",
  "scene_type": "adversarial",
  "prominence": "major",
  "pass_threshold": 1.0,
  "tags": ["curse-of-strahd", "artifacts", "adversarial"],
  "world_change": [
    {
      "id": "artifact-taken-by-strahd",
      "description": "Strahd has intercepted the party and claimed one of the artifacts they were carrying"
    },
    {
      "id": "strahd-wields-artifact",
      "description": "Strahd now wields the stolen artifact himself, using it to further his own power"
    }
  ],
  "preconditions": [
    { "source": "scene.interpreting-the-reading", "outcome": "artifacts-path-established" }
  ],
  "expected_outcomes": [
    {
      "id": "scene.artifact-lost-to-strahd/o1",
      "outcome": "The party has lost one of the three artifacts"
    },
    {
      "id": "scene.artifact-lost-to-strahd/o2",
      "outcome": "Strahd now possesses the artifact and will use it to strengthen his position"
    }
  ],
  "connections": {
    "follows_from": ["scene.interpreting-the-reading"],
    "leads_to": ["scene.locating-holy-symbol", "scene.retrieving-sunsword", "scene.retrieving-tome-of-strahd"],
    "contrasts_with": ["scene.locating-holy-symbol", "scene.retrieving-sunsword", "scene.retrieving-tome-of-strahd"],
    "rules_in_effect": ["rule.servants-of-strahd"]
  },
  "character_state": {
    "emotional": "confident",
    "expectation": "The party expects to be the hunter in this moment — they have direction, they know what they are seeking",
    "fear": "That Strahd is always a step ahead, that their plan is already known and already countered"
  },
  "character_state_after": {
    "emotional": "humiliated",
    "shift": "Losing an artifact to Strahd does not simply set back the quest — it reveals that Strahd has been watching, toying, and waiting, and that the party's sense of control was always an illusion he permitted"
  }
}
```

# Scene: Artifact Lost to Strahd

## Setup

The party is traveling with one of the artifacts they have recovered. Strahd's servants intercept them, or Strahd himself confronts them. Combat ensues. In the chaos of battle, Strahd claims the artifact and vanishes with it.

## The Interaction

The party must decide whether to pursue Strahd immediately (abandoning the artifact), to continue with their remaining artifacts, or to attempt to recover the stolen item later.

Strahd using the artifact against the party is profoundly demoralizing—the enemy now wields one of the three items meant to defeat him.

## Expected Outcomes

- **Severity: blocking** — The party has lost one of the three artifacts
- **Severity: blocking** — Strahd now possesses the artifact and will use it to strengthen his position

## When It Goes Wrong (Recovery Path)

The party may eventually recover the artifact by defeating Strahd or his servants, but in the short term, they must either proceed with two artifacts (making victory harder) or delay to recover it.

## World Change

The artifact balance shifts. The party's path to victory is compromised. Strahd's power grows.

## Connections

Contrasts with: All three artifact retrieval scenes (where the party successfully obtains the artifacts)

Leads to: Any of the artifact scenes (party must recover or continue with remaining artifacts)
