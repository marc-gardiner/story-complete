```json
{
  "id": "scene.convincing-van-richten",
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
      "source": "scene.van-richten-first-contact",
      "outcome": "van-richten-found"
    }
  ],
  "world_change": [
    {
      "id": "van-richten-allied",
      "description": "Rudolph van Richten has agreed to join the party and lend his expertise and skill to their fight against Strahd"
    }
  ],
  "tags": [
    "curse-of-strahd",
    "allies",
    "van-richten"
  ],
  "expected_outcomes": [
    {
      "id": "scene.convincing-van-richten/o1",
      "outcome": "Van Richten has been convinced and has agreed to join the party's cause"
    },
    {
      "id": "scene.convincing-van-richten/o2",
      "outcome": "The party now has access to Van Richten's knowledge, skill, and resources"
    },
    {
      "id": "scene.convincing-van-richten/o3",
      "outcome": "The party understands that they have gained a powerful ally but also a mentor figure who will guide and advise them"
    }
  ],
  "connections": {
    "follows_from": [
      "scene.van-richten-first-contact"
    ],
    "leads_to": [
      "scene.ezmerelda-joins"
    ],
    "rules_in_effect": []
  },
  "secondary_characters": [
    "character.rudolph-van-richten"
  ],
  "character_state": {
    "emotional": "anxious",
    "expectation": "The party expects to need to argue their case — to perform competence under a skeptic's gaze",
    "fear": "That no argument will be enough, that Van Richten's grief and failure are a wall no evidence can breach"
  },
  "character_state_after": {
    "emotional": "relieved",
    "shift": "Van Richten's agreement is not enthusiasm — it is a tired man choosing to try once more — and the party feels the gravity of what they have asked him to risk, not just what they have gained"
  }
}
```

# Scene: Convincing Van Richten

## Setup

The party sits with Van Richten. They may show him the Tarokka reading, or they may appeal to his sense of justice and his desire to see Strahd defeated. They may promise him that this time will be different, that they have what it takes to succeed. Van Richten listens, his aged face unreadable. He has heard promises before. He has lost wars before.

## The Interaction

The party must convince Van Richten through a combination of demonstration (showing they have artifacts or capability), empathy (understanding his past failures and losses), and determination (proving they are not reckless or foolish). Van Richten does not require grand gestures—he requires evidence that the party has a real plan, real preparation, and real commitment.

If the party can show that they have the Tarokka reading, that they know where artifacts are, that they have already gathered allies or resources, Van Richten will be moved. He will see in them the first glimmer of hope he has felt in years.

## Expected Outcomes

- **Severity: blocking** — Van Richten has been convinced and has agreed to join the party's cause
- **Severity: blocking** — The party now has access to Van Richten's knowledge, skill, and resources
- **Severity: warning** — The party understands that they have gained a powerful ally but also a mentor figure who will guide and advise them

## When It Goes Wrong

If the party fails to convince Van Richten, he will send them away (but will not attack them). He will remain a neutral third party—helpful if the party can convince him again, but not actively allied. The party will lose his expertise at the critical moment.

## World Change

Van Richten has made the decision that has haunted him for decades: to trust others with his mission. He has joined the party. With him comes decades of knowledge about Strahd's weaknesses, his history, his servants, and his domain. The party is now significantly more capable.

More importantly, Van Richten has hope again. He believes the party might actually succeed.

## Connections

Follows from: `scene.van-richten-first-contact`

Leads to: `scene.ezmerelda-joins` (Van Richten may introduce his associate)

Objects: `object.expert-hunter` (Van Richten is a master of hunting monsters)
