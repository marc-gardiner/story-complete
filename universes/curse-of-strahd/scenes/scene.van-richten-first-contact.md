```json
{
  "id": "scene.van-richten-first-contact",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "primary_character": "character.adventuring-party",
  "location": "location.barovia-realm",
  "object": "object.expert-hunter",
  "scene_type": "standard",
  "prominence": "major",
  "pass_threshold": 1.0,
  "preconditions": [
    {
      "source": "scene.searching-for-van-richten",
      "outcome": "van-richten-sought"
    }
  ],
  "world_change": [
    {
      "id": "van-richten-found",
      "description": "The party has located Rudolph van Richten and made initial contact with him"
    }
  ],
  "tags": [
    "curse-of-strahd",
    "allies",
    "van-richten"
  ],
  "expected_outcomes": [
    {
      "id": "scene.van-richten-first-contact/o1",
      "outcome": "The party has found Van Richten and survived his initial suspicion"
    },
    {
      "id": "scene.van-richten-first-contact/o2",
      "outcome": "Van Richten has acknowledged the party and will at least hear their proposal"
    },
    {
      "id": "scene.van-richten-first-contact/o3",
      "outcome": "The party understands the depth of Van Richten's commitment to fighting Strahd and the cost it has taken on him"
    }
  ],
  "connections": {
    "follows_from": [
      "scene.searching-for-van-richten"
    ],
    "leads_to": [
      "scene.convincing-van-richten"
    ],
    "rules_in_effect": []
  },
  "secondary_characters": [
    "character.rudolph-van-richten"
  ],
  "character_state": {
    "emotional": "confident",
    "expectation": "The party expects their arrival and the Tarokka's endorsement to be sufficient — that a legend will recognize other heroes",
    "fear": "That Van Richten's suspicion will be a wall they cannot climb, and that the fated ally will turn them away"
  },
  "character_state_after": {
    "emotional": "moved",
    "shift": "Van Richten's wariness has shown the party that past failures have costs that still compound — they realize they must prove themselves rather than simply claim their fated role"
  }
}
```

# Scene: Van Richten's First Contact

## Setup

The party has found Rudolph van Richten. He is old, scarred, and carries the weight of decades of fighting a war he could never fully win. His first reaction to being discovered is not joy but suspicion and fear. Who sent them? How did they find him? Are they Strahd's servants, or fools who have wandered into danger?

## The Interaction

Van Richten's initial response is defensive. He may attempt to escape, to lie about his identity, or to threaten the party. But if the party can convince him (through mentioning Madam Eva, through demonstrating they have the artifacts, through showing they are serious and capable), he will listen. He is wary, but he will hear them out.

This scene is confrontational but not necessarily violent. Van Richten is testing the party, assessing whether they are truly as capable as they claim to be. He has been disappointed before. He will not risk his life or what remains of his purpose on false hope.

## Expected Outcomes

- **Severity: blocking** — The party has found Van Richten and survived his initial suspicion
- **Severity: blocking** — Van Richten has acknowledged the party and will at least hear their proposal
- **Severity: warning** — The party understands the depth of Van Richten's commitment to fighting Strahd and the cost it has taken on him

## When It Goes Wrong

If the party is disrespectful or shows weakness, Van Richten may refuse to engage further. He may flee and become very difficult to find again. If the party threatens him or acts aggressively, he may fight—and an old monster hunter is far more dangerous than his age suggests.

## World Change

The party has made contact with the legendary vampire hunter. Whether he will join them remains to be seen, but the door to alliance is now open. Van Richten has agreed to listen, which is the first step toward convincing him to fight.

## Connections

Follows from: `scene.searching-for-van-richten`

Leads to: `scene.convincing-van-richten` (the party must now persuade him to join)
