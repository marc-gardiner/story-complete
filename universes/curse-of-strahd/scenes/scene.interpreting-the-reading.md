```json
{
  "id": "scene.interpreting-the-reading",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "primary_character": "character.adventuring-party",
  "location": "location.barovia-realm",
  "object": "object.tarokka-deck",
  "scene_type": ["resolution", "happy-path"],
  "prominence": "major",
  "pass_threshold": 1.0,
  "preconditions": [
    {
      "source": "scene.tarokka-reading",
      "outcome": "holy-symbol-location-known"
    },
    {
      "source": "scene.tarokka-reading",
      "outcome": "sunsword-location-known"
    },
    {
      "source": "scene.tarokka-reading",
      "outcome": "tome-location-known"
    },
    {
      "source": "scene.tarokka-reading",
      "outcome": "key-ally-identified"
    }
  ],
  "world_change": [
    {
      "id": "artifacts-path-established",
      "description": "The party has understood the Tarokka reading and established their path forward: find the artifacts and the ally, then confront Strahd"
    }
  ],
  "tags": [
    "curse-of-strahd",
    "tarokka",
    "decision"
  ],
  "expected_outcomes": [
    {
      "id": "scene.interpreting-the-reading/o1",
      "outcome": "The party has accepted (or rejected and then later accepted) the Tarokka reading as truth"
    },
    {
      "id": "scene.interpreting-the-reading/o2",
      "outcome": "The party understands that their next objectives are: find the three artifacts, find and convince the ally, then confront Strahd"
    },
    {
      "id": "scene.interpreting-the-reading/o3",
      "outcome": "The party begins to feel the weight of their mission and the realization that they are no longer free agents but participants in a larger story"
    }
  ],
  "connections": {
    "follows_from": [
      "scene.tarokka-reading"
    ],
    "leads_to": [
      "story.gather-the-allies",
      "story.collect-the-artifacts"
    ],
    "rules_in_effect": []
  },
  "secondary_characters": [
    "character.madam-eva"
  ],
  "character_state": {
    "emotional": "confused",
    "expectation": "The party expects to debate the reading and perhaps find a reason to question it — to retain some sense that their choices are their own",
    "fear": "That accepting the reading means accepting they are not free agents but instruments of a fate already written"
  },
  "character_state_after": {
    "emotional": "courageous",
    "shift": "The party has stopped resisting the weight of the mission and chosen to carry it — the shift from refugee to quester is internal, not external, and this is the moment it happens"
  }
}
```

# Scene: Interpreting the Reading

## Setup

The party emerges from Madam Eva's tent or steps back from her presence, carrying the weight of the reading. The immediate shock is beginning to wear off. Questions arise: How do they understand these locations? Are the artifacts actually where the cards say they are, or is this prophecy that could still change? What does it mean that the ally is named? And most fundamentally: What do they do now?

## The Interaction

The party must process what they have learned and decide on a path. This is not a combat scene or a challenge to overcome—it is a moment of decision. The party may:
- Question the reading and what it means
- Discuss the implications of the four revelations
- Debate whether to pursue all artifacts or focus on specific ones
- Consider where to go first

Madam Eva, if present, may answer questions with cryptic wisdom: "The cards do not lie, but mortals often misunderstand them. What is revealed is what is. What remains hidden is for you to discover."

The party may also realize something crucial: they now have multiple paths forward and must choose which to pursue first. This decision, though not mechanically challenging, is narratively important.

## Expected Outcomes

- **Severity: blocking** — The party has accepted (or rejected and then later accepted) the Tarokka reading as truth
- **Severity: blocking** — The party understands that their next objectives are: find the three artifacts, find and convince the ally, then confront Strahd
- **Severity: warning** — The party begins to feel the weight of their mission and the realization that they are no longer free agents but participants in a larger story

## When It Goes Wrong

If the party becomes paralyzed by the magnitude of the task, they may fail to act. Days or weeks may pass in indecision. During this time, Strahd's interest in them deepens—he may send servants, or he may manifest directly to push them toward action. Strahd wants them to succeed (to a point) because he desires a worthy challenge.

If the party rejects the reading entirely and decides to pursue their own goals, they may find that Strahd orchestrates events to force them back onto the path the cards revealed. Fate is persistent in Barovia.

## World Change

The party has moved from being refugees in a strange land to being agents of a mission. The reading has given them purpose and direction. They now know what to pursue and what must be accomplished. Multiple story paths now become available:
- `story.gather-the-allies` (find the fated ally first)
- `story.collect-the-artifacts` (seek the three items)

The party can pursue these in parallel or sequentially. The reading has produced the conditions that gate these stories, so both are now accessible.

## Connections

Follows from: `scene.tarokka-reading`

Leads to: `story.gather-the-allies` and `story.collect-the-artifacts` (both are now possible)
