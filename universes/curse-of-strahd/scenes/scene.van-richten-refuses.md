```json
{
  "id": "scene.van-richten-refuses",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "primary_character": "character.adventuring-party",
  "secondary_characters": ["character.rudolph-van-richten"],
  "location": "location.barovia-realm",
  "object": "object.expert-hunter",
  "scene_type": "adversarial",
  "prominence": "major",
  "pass_threshold": 1.0,
  "tags": ["curse-of-strahd", "allies", "van-richten", "adversarial"],
  "world_change": [
    {
      "id": "van-richten-refuses",
      "description": "Van Richten has refused to join the party and will not aid them"
    },
    {
      "id": "van-richten-neutral",
      "description": "Van Richten remains neutral but will not provide assistance or support"
    }
  ],
  "preconditions": [
    { "source": "scene.van-richten-first-contact", "outcome": "van-richten-found" }
  ],
  "expected_outcomes": [
    {
      "id": "scene.van-richten-refuses/o1",
      "outcome": "Van Richten refuses to join the party"
    },
    {
      "id": "scene.van-richten-refuses/o2",
      "outcome": "The party has lost access to decades of expertise and tactical knowledge"
    }
  ],
  "connections": {
    "follows_from": ["scene.van-richten-first-contact"],
    "leads_to": ["scene.ezmerelda-joins"],
    "contrasts_with": ["scene.convincing-van-richten"],
    "rules_in_effect": []
  },
  "character_state": {
    "emotional": "nervous",
    "expectation": "The party expects their sincerity or preparation to be visible enough to break through Van Richten's hesitation",
    "fear": "That they have already shown some flaw — overconfidence, lack of evidence, or disrespect — that has already closed the door"
  },
  "character_state_after": {
    "emotional": "ashamed",
    "shift": "The refusal confronts the party with the gap between who they believe themselves to be and who Van Richten sees — they must reckon with what they failed to demonstrate"
  }
}
```

# Scene: Van Richten Refuses

## Setup

The party approaches Van Richten with their proposition. He listens, but something they say or do convinces him that they are not ready. Perhaps they seem too confident without having proven themselves. Perhaps they lack the artifacts. Perhaps they treated him disrespectfully. Whatever the reason, Van Richten decides he cannot trust them with his mission.

## The Interaction

Van Richten refuses clearly and finally. He will not aid them. He may not attack them, but he will not help. He may suggest they leave him alone and pursue their path without him. The door to alliance is closed—at least for now.

## Expected Outcomes

- **Severity: blocking** — Van Richten refuses to join the party
- **Severity: warning** — The party has lost access to decades of expertise and tactical knowledge

## When It Goes Wrong (Recovery Path)

The party may find a way to earn Van Richten's trust later by proving themselves through action, but in the immediate aftermath, they must proceed without him. Ezmerelda may still join them (if they can convince her independently), but the core ally is lost.

## World Change

Van Richten remains neutral. He will not oppose the party, but he will not assist them. The party must face Strahd without his knowledge and expertise.

## Connections

Contrasts with: `scene.convincing-van-richten` (the happy path where Van Richten agrees to help)

Leads to: `scene.ezmerelda-joins` (Ezmerelda may join independently)
