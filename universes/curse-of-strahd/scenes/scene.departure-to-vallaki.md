```json
{
  "id": "scene.departure-to-vallaki",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "primary_character": "character.adventuring-party",
  "location": "location.village-of-barovia",
  "object": "object.barovia-roads",
  "scene_type": ["interlude", "happy-path", "resolution"],
  "prominence": "major",
  "pass_threshold": 1.0,
  "preconditions": [
    {
      "source": "scene.strahd-first-invitation",
      "outcome": "strahd-aware-of-party"
    }
  ],
  "world_change": [
    {
      "id": "vallaki-journey-begun",
      "description": "The party has departed the Village of Barovia, traveling northward toward Vallaki with Ireena"
    },
    {
      "id": "arrival-in-barovia-story-resolved",
      "description": "The party has navigated their first moments in Barovia and chosen a direction forward"
    }
  ],
  "tags": [
    "curse-of-strahd",
    "arrival",
    "journey"
  ],
  "expected_outcomes": [
    {
      "id": "scene.departure-to-vallaki/o1",
      "outcome": "The party has successfully departed the Village of Barovia and begun their journey northward"
    },
    {
      "id": "scene.departure-to-vallaki/o2",
      "outcome": "The party understands that Barovia is vast and filled with dangers at every turn"
    },
    {
      "id": "scene.departure-to-vallaki/o3",
      "outcome": "The party begins to grasp that the curse extends to the very land itself"
    }
  ],
  "connections": {
    "follows_from": [
      "scene.strahd-first-invitation"
    ],
    "leads_to": [
      "story.tarokka-reading"
    ],
    "rules_in_effect": [
      "rule.eternal-curse",
      "rule.darkness-eternal",
      "rule.servants-of-strahd"
    ]
  },
  "secondary_characters": [
    "character.ireena-kolyana"
  ],
  "character_state": {
    "emotional": "worried",
    "expectation": "The party hopes that forward motion means progress — that moving away from the village moves them away from immediate danger",
    "fear": "That the road will confirm there is no safe place in Barovia, only different kinds of danger"
  },
  "character_state_after": {
    "emotional": "courageous",
    "shift": "The party has accepted that they are not travelers passing through — they are participants in this world's suffering, and the only direction that makes sense is toward the thing that caused it"
  }
}
```

# Scene: Departure to Vallaki

## Setup

The party has made a choice. Whether they accepted Strahd's invitation (with plans to prepare first) or refused it (with plans to resist him), the next step is the same: they must leave the Village of Barovia. Vallaki to the north is spoken of as a place of relative safety—walls, a burgomaster, the semblance of civilization. Ireena may accompany them (if they promised to help) or she may remain (if they failed to convince her to leave). The road north is said to be passable, though nothing in Barovia is truly safe.

## The Interaction

The journey north is haunted. The road is clear enough to follow, but travel is slow. The fog does not lift. The darkness remains. At night, sounds come from the woods—not animal sounds, but something else. Human voices calling, or almost-human voices. Once, the party may see figures standing by the road, watching them pass. The figures do not move or speak. They simply watch.

If Ireena travels with the party, she is vigilant and capable. She is not helpless, but she is afraid. She confesses, over days of travel, that Strahd has marked her in some way—that she can feel his presence always, like a weight on her spirit.

## Expected Outcomes

- **Severity: blocking** — The party has successfully departed the Village of Barovia and begun their journey northward
- **Severity: blocking** — The party understands that Barovia is vast and filled with dangers at every turn
- **Severity: warning** — The party begins to grasp that the curse extends to the very land itself

## When It Goes Wrong

If Strahd's servants intercept the party on the road, combat is likely. If the party is defeated, they will be captured and brought to Castle Ravenloft, starting a very different sequence of scenes.

If the party abandons Ireena on the road or becomes separated from her, Strahd's servants will find her. She may be taken or she may be killed, depending on Strahd's mood.

## World Change

The party has committed to a direction. Whether they are fleeing from Strahd, preparing to meet him, or seeking knowledge to defeat him, they are now in motion. The passive state of arrival has ended. The active state of questing has begun.

The story of Arrival in Barovia is resolved. The next act can begin.

## Connections

Follows from: `scene.strahd-first-invitation`

Leads to: `story.tarokka-reading` (the party seeks knowledge)

Rules in effect: `rule.eternal-curse`, `rule.darkness-eternal`, `rule.servants-of-strahd`
