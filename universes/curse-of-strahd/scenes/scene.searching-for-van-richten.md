```json
{
  "id": "scene.searching-for-van-richten",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "primary_character": "character.adventuring-party",
  "location": "location.barovia-realm",
  "object": "object.expert-hunter",
  "scene_type": "threshold",
  "prominence": "major",
  "pass_threshold": 1.0,
  "preconditions": [
    {
      "source": "condition.key-ally-identified",
      "outcome": "key-ally-identified"
    }
  ],
  "world_change": [
    {
      "id": "van-richten-sought",
      "description": "The party has begun searching for Rudolph van Richten, the legendary vampire hunter"
    }
  ],
  "tags": [
    "curse-of-strahd",
    "allies",
    "van-richten"
  ],
  "expected_outcomes": [
    {
      "id": "scene.searching-for-van-richten/o1",
      "outcome": "The party has searched for Van Richten and found his location or learned his current hiding place"
    },
    {
      "id": "scene.searching-for-van-richten/o2",
      "outcome": "The party understands that the allies they seek are themselves hunted or hiding"
    }
  ],
  "connections": {
    "follows_from": [
      "scene.interpreting-the-reading"
    ],
    "leads_to": [
      "scene.van-richten-first-contact"
    ],
    "rules_in_effect": [
      "rule.servants-of-strahd"
    ]
  },
  "character_state": {
    "emotional": "hopeful",
    "expectation": "The party expects to find Van Richten ready to be recruited — a legendary hunter who surely wants to finish what he started",
    "fear": "That the man they find will be a shadow of the legend, or that he will refuse them and they will face Strahd alone"
  },
  "character_state_after": {
    "emotional": "confident",
    "shift": "The search itself — the false leads, the evasive villagers, the weeks of uncertainty — has tested the party's commitment; finding Van Richten's trail means they have earned the right to knock on his door"
  }
}
```

# Scene: Searching for Van Richten

## Setup

The party has learned (from the Tarokka, from NPCs, or from their own investigation) that they seek Rudolph van Richten, an elderly monster hunter with decades of experience fighting Strahd. He is somewhere in Barovia—possibly in Vallaki, possibly in the mountains, possibly hiding in a ruined building. The party must search for him. This is not a combat encounter but an investigation: following rumors, asking questions in taverns, exploring likely locations.

## The Interaction

Van Richten is in Barovia, but he does not want to be found. He has learned, through hard experience, that drawing attention to himself invites Strahd's wrath. He hides carefully and moves cautiously. The party's search may take days or weeks. They may follow false leads. They may be turned in the wrong direction by villagers who are afraid of Strahd's servants.

Eventually, through persistence and good fortune (or through being led there by fate), the party discovers Van Richten—perhaps disguised, perhaps in disguise as "Alanik Ray," a scholar, or perhaps simply hiding and watching those who pass through.

## Expected Outcomes

- **Severity: blocking** — The party has searched for Van Richten and found his location or learned his current hiding place
- **Severity: warning** — The party understands that the allies they seek are themselves hunted or hiding

## When It Goes Wrong

If the party's search is loud or indiscreet, word may reach Strahd's servants. They may be ambushed, or Van Richten may flee further, making him even harder to find.

If the party gives up on the search, they may later encounter Van Richten by chance, or they may miss the opportunity to recruit him entirely.

## World Change

The party has begun their quest to find the ally. They are now actively searching, asking questions, and pursuing leads. The search itself may be relatively uneventful or filled with small challenges and encounters.

## Connections

Follows from: `scene.interpreting-the-reading`

Leads to: `scene.van-richten-first-contact` (the party finds him)
