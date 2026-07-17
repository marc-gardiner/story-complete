```json
{
  "id": "scene.festival-preparations",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "primary_character": "character.adventuring-party",
  "location": "location.vallaki",
  "object": "object.festival-of-blazing-sun",
  "scene_type": "standard",
  "prominence": "minor",
  "pass_threshold": 0.85,
  "preconditions": [
    {
      "source": "scene.meeting-baron-vallakovich",
      "outcome": "baron-assessed"
    }
  ],
  "world_change": [
    {
      "id": "festival-compliance-established",
      "description": "The party has either complied with festival preparations or begun to resist the Baron's authority, establishing their political position in Vallaki"
    }
  ],
  "secondary_characters": [],
  "character_state": {
    "emotional": "resigned",
    "expectation": "The party expects the festival preparation to be perfunctory compliance with an annoying local custom",
    "fear": "That genuine compliance means becoming part of the system, while resistance means becoming a target before they are ready"
  },
  "character_state_after": {
    "emotional": "calculating",
    "shift": "The party has taken a position — visible compliance or quiet resistance — and the town has begun to form an opinion of them accordingly"
  },
  "expected_outcomes": [
    {
      "id": "scene.festival-preparations/o1",
      "outcome": "The party completes festival preparation tasks at some level — visible compliance, however grudging"
    },
    {
      "id": "scene.festival-preparations/o2",
      "outcome": "The party gathers at least one piece of useful social intelligence through the preparatory work"
    },
    {
      "id": "scene.festival-preparations/o3",
      "outcome": "The party's chosen level of compliance is observed and logged by at least one of the Baron's informants in the crowd"
    }
  ],
  "connections": {
    "follows_from": [
      "scene.meeting-baron-vallakovich"
    ],
    "leads_to": [
      "scene.festival-of-blazing-sun"
    ],
    "contrasts_with": [],
    "rules_in_effect": [
      "rule.eternal-curse"
    ]
  },
  "tags": ["curse-of-strahd", "vallaki", "social", "politics", "minor"]
}
```

# Scene: Festival Preparations

## Setup

Vallaki on festival week looks like a town rehearsing a play that it has performed too many times to believe in but cannot afford to stop. Townspeople hang new bunting over old bunting. Wagons are repainted. Children are drilled in a song whose words everyone knows and nobody means. The guards circulate through the market reminding vendors that their storefronts must display festival decorations. There is a specific list. The list is enforced.

The party has been given to understand, with the polite certainty of a threat that does not need to announce itself, that participation is expected.

## The Interaction

Festival preparation in Vallaki means two things. The first is visible: decorating whatever space the party occupies — their lodgings at the Blue Water Inn, or wherever they are staying — with the provided materials. The festival kit includes yellow fabric, paper sunburst shapes, and a printed broadsheet with approved festival language. The party is expected to display these materials publicly.

The second is social. The festival preparations include communal tasks distributed through the neighborhood: someone carries the icon, someone coordinates the procession route, someone is responsible for maintaining the specific rhythm of the celebratory music. Being new in town means being assigned the tasks nobody else wants.

The party has choices here. They can comply fully and enthusiastically, which integrates them into the social fabric and gives them information — conversations during prep are candid in the way that shared tedium makes conversations candid. They can comply minimally, putting up the decorations but disengaging otherwise, which is visible and noted but not technically punishable. They can quietly subvert — asking questions, making observations that plant doubt, building the groundwork for the disruption that may come at the festival itself. Or they can refuse outright, which will have immediate consequences.

The most useful thing that happens during festival preparations is eavesdropping. Townspeople assigned to work alongside the party will, if handled with care, say things they should not say: complaints about the Baron, mentions of the stockade, references to people who disappeared after expressing the wrong opinion. Vallaki's political situation is more fragile than the festival bunting suggests.

## Expected Outcomes

- **Severity: blocking** — The party completes festival preparation tasks at some level — visible compliance, however grudging
- **Severity: warning** — The party gathers at least one piece of useful social intelligence through the preparatory work
- **Severity: warning** — The party's chosen level of compliance is observed and logged by at least one of the Baron's informants in the crowd

## When It Goes Wrong

If the party refuses all participation and is obvious about it, they are brought before the Baron's guards by the end of the day. They are given a formal warning and told that a second refusal will result in stockade time. This is not a bluff.

If the party attempts to actively spread anti-Baron sentiment during the preparations — organizing resistance, questioning the festival openly in crowds — they will find that Vallaki's social fabric is more afraid than angry, and their efforts will be reported rather than supported. The underground resistance (Lady Wachter's faction) is more discreet and less immediately available.

## World Change

The party's political alignment in Vallaki is now legible to the town. They are either the newcomers who play along (useful to the Baron, potentially trusted), the newcomers who resist (a problem to be managed), or the newcomers who are quietly asking interesting questions (potentially interesting to Lady Wachter). Each position opens different subsequent scenes.

## Connections

Follows from: `scene.meeting-baron-vallakovich`

Leads to: `scene.festival-of-blazing-sun`

Objects involved: `object.festival-of-blazing-sun` (the festival apparatus is the central social mechanism of Vallaki)

Rules in effect: `rule.eternal-curse` (the festival exists as a response to the curse, however misguided)
