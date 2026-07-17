```json
{
  "id": "scene.van-richten-identity-revealed",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "primary_character": "character.adventuring-party",
  "location": "location.blue-water-inn",
  "object": "object.expert-hunter",
  "scene_type": "standard",
  "prominence": "major",
  "pass_threshold": 0.85,
  "preconditions": [
    {
      "source": "scene.rictavio-at-blue-water-inn",
      "outcome": "rictavio-encountered"
    }
  ],
  "world_change": [
    {
      "id": "van-richten-unmasked",
      "description": "Rudolph Van Richten's true identity is known to the party; he can no longer safely use the Rictavio disguise in Vallaki"
    }
  ],
  "secondary_characters": [
    "character.rudolph-van-richten"
  ],
  "character_state": {
    "emotional": "determined",
    "expectation": "The party expects to confront the disguised figure and confirm their suspicion that he is something more than a carnival master",
    "fear": "That he will deny everything, or that he will confirm who he is and immediately refuse to help"
  },
  "character_state_after": {
    "emotional": "sobered",
    "shift": "Van Richten is everything his reputation promised — knowledgeable, capable, and deeply damaged by the cost of what he knows — and his reluctance to engage is not cowardice but a calculation based on consequences the party cannot yet fully appreciate"
  },
  "expected_outcomes": [
    {
      "id": "scene.van-richten-identity-revealed/o1",
      "outcome": "Rudolph Van Richten is revealed; the party knows who he is and what he knows"
    },
    {
      "id": "scene.van-richten-identity-revealed/o2",
      "outcome": "Van Richten shares his operational knowledge of Strahd, which upgrades the party's intelligence baseline significantly"
    },
    {
      "id": "scene.van-richten-identity-revealed/o3",
      "outcome": "Van Richten does not commit to direct cooperation but remains accessible — which is better than rejection but less than the alliance the party might have hoped for"
    }
  ],
  "connections": {
    "follows_from": [
      "scene.rictavio-at-blue-water-inn"
    ],
    "leads_to": [
      "scene.searching-for-van-richten",
      "scene.arabelle-missing"
    ],
    "contrasts_with": [],
    "rules_in_effect": [
      "rule.strahd-dominion"
    ]
  },
  "tags": ["curse-of-strahd", "vallaki", "van-richten", "revelation", "ally", "hunter"]
}
```

# Scene: Van Richten Unmasked

## Setup

The confrontation with Rictavio needs to happen away from the common room — in his private chamber at the inn, or in a quiet alley, or in the wagon outside town that is now available as a possibility. The key constraint is that what is said in this conversation must not be overheard. Van Richten will not speak freely where he can be heard, and he is very good at knowing when he can be heard.

## The Interaction

When the party presents what they know — their evidence, their observations, their suspicions — Van Richten listens without interruption. He has the quality of a person who is deciding, in real time, whether the situation has crossed the threshold that requires honesty. When they finish, he is quiet for a moment.

Then he tells them the truth. His name is Rudolph Van Richten. He is, as they suspect, the author of the monster-hunting guides. He has been in Barovia before, years ago. He came back because Barovia is his unfinished business and because he is, despite his better judgment, not able to leave unfinished business alone.

He tells them what he knows about Strahd: not the folklore, not the legend, but the practical operational intelligence of someone who has studied this specific creature for decades. What Strahd is capable of. What his limitations are. What has been tried. He does not hold back on the failures.

He also tells them about the cost. People who travel with Rudolph Van Richten tend to die. This is not speculation — it is his history. He names the ones he has lost, briefly, in the tone of a man who has made peace with something that he also cannot fully accept. He is not being dramatic. He is providing a risk disclosure.

He will not formally join the party. He will not commit to accompanying them. But he will share what he knows, and he will be available — at a distance, as a resource — for as long as he is in Barovia and alive. This is not nothing.

He also mentions, carefully, that he has been keeping an eye on a Vistani girl named Arabelle, who is — he believes — the subject of a Vistani prophecy that makes her important to whatever is happening in Barovia. He does not explain fully. He is not sure the party is ready for the full explanation yet.

## Expected Outcomes

- **Severity: blocking** — Rudolph Van Richten is revealed; the party knows who he is and what he knows
- **Severity: blocking** — Van Richten shares his operational knowledge of Strahd, which upgrades the party's intelligence baseline significantly
- **Severity: warning** — Van Richten does not commit to direct cooperation but remains accessible — which is better than rejection but less than the alliance the party might have hoped for

## When It Goes Wrong

If the confrontation happens in a way that exposes Van Richten's identity publicly — in the common room, during a festival, with guards present — Van Richten will be forced to flee Vallaki immediately. He will be angry at the party's carelessness. Any subsequent cooperation will be strained and transactional.

If the party presses Van Richten for commitment he is not willing to give — demanding he join them, threatening to expose him — the relationship sours. He will still provide his intelligence, because it is the right thing to do, but he will do it with the cold precision of someone who has written the party off as reckless.

## World Change

Rudolph Van Richten is now a known quantity in the party's strategic picture. His knowledge is accessible. His involvement in the Arabelle situation is a thread that will shortly become urgent. The party's intelligence on Strahd is substantially improved.

## Connections

Follows from: `scene.rictavio-at-blue-water-inn`

Leads to: `scene.searching-for-van-richten` (the formal ally recruitment path), `scene.arabelle-missing` (the immediate crisis Van Richten has complicated)

Objects involved: `object.expert-hunter` (Van Richten embodies the expertise this object represents)

Rules in effect: `rule.strahd-dominion` (Van Richten's caution is shaped by his knowledge of how completely Strahd controls information flow in Barovia)
