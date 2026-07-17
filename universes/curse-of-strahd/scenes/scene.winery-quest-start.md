```json
{
  "id": "scene.winery-quest-start",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "primary_character": "character.adventuring-party",
  "location": "location.wizard-of-wines",
  "object": "object.winery-gems",
  "scene_type": "threshold",
  "prominence": "moderate",
  "pass_threshold": 0.8,
  "preconditions": [
    "The party has heard that the Wizard of Wines winery has been overrun by druids and vine blights"
  ],
  "world_change": [
    {
      "id": "winery-quest-accepted",
      "description": "The party has agreed to help the Martikovs clear the winery of druids and blights"
    },
    {
      "id": "winery-quest-declined",
      "description": "The party refused the quest; the winery stays closed and the wine shipments remain disrupted (grounds: prose — 'If the party refuses the quest, Davian accepts the refusal without argument. But the winery remains closed')",
      "outcome_type": "state-change"
    }
  ],
  "secondary_characters": [
    "character.davian-martikov"
  ],
  "character_state": {
    "emotional": "sympathetic",
    "expectation": "A winery problem \u2014 druids and plant creatures \u2014 sounds concrete and solvable compared to the supernatural weight of Strahd",
    "fear": "That even a solvable problem in Barovia is more complicated than it appears, and that the Martikovs are not telling them everything"
  },
  "character_state_after": {
    "emotional": "committed",
    "shift": "The party has accepted an obligation to people who need them \u2014 in Barovia, that is rare enough to matter"
  },
  "expected_outcomes": [
    {
      "id": "scene.winery-quest-start/o1",
      "outcome": "The party has accepted the quest and understands its three components: clearing the winery itself, disrupting the Yester Hill ritual, and confronting Baba Lysaga in Berez"
    },
    {
      "id": "scene.winery-quest-start/o2",
      "outcome": "The party knows Davian Martikov and his family are wereravens and potential allies with intelligence about the region"
    },
    {
      "id": "scene.winery-quest-start/o3",
      "outcome": "If the party negotiates poorly or insults Davian in the process of accepting, he will provide the minimum required information and will not extend any additional Martikov resources"
    }
  ],
  "connections": {
    "follows_from": [
      "scene.departure-to-vallaki"
    ],
    "leads_to": [
      "scene.yester-hill-ritual",
      "scene.ruins-of-berez-approach"
    ],
    "contrasts_with": [],
    "rules_in_effect": [
      "rule.eternal-curse"
    ]
  },
  "tags": [
    "curse-of-strahd",
    "wizard-of-wines",
    "davian-martikov",
    "wereravens",
    "threshold",
    "winery-gems"
  ]
}
```

# Scene: The Martikovs Ask for Help

## Setup

The Wizard of Wines winery is a low stone building surrounded by vineyard rows, and at the edge of those rows is the treeline, and at the treeline is movement. The wereravens of the Martikov family stand in the road before the building — or sit on fence posts in bird form, watching the building's windows with the attention of people whose home has been taken. Davian Martikov, patriarch of the family, stands at the front of the group with his arms crossed and his jaw set.

He watches the party approach with the calibrated wariness of a man who has learned to measure strangers quickly. Then he decides.

## The Interaction

Davian is not a man who asks for help easily. He explains the situation in the fewest words that convey it: the winery was overrun by druids from the forest and the vine blights they command. His family was driven out. The winery is the primary source of wine for the towns of Barovia, and wine is how the towns stay functional — it is the one comfort that keeps people from complete despair, and the druids know it. He does not know if the druids understand the effect they are having, or if destroying that comfort is the point.

He tells the party there are three magical gemstones — seeds, he calls them — that give the vineyard its particular quality. The druids stole all three. One is inside the winery; one has been taken to Yester Hill to fuel a ritual; one is in the possession of Baba Lysaga in the ruins of Berez. The winery cannot produce properly without all three.

He can offer shelter, information about the surrounding area, and the goodwill of the wereravens — which he names without explaining what that means, in the way of someone used to being taken at face value in that claim. If the party is heading toward the Abbey or toward Yester Hill, the path already passes through territory the wereravens know.

He does not pretend it will be easy. He does not offer more than he has. He waits.

## Expected Outcomes

- **Severity: blocking** — The party has accepted the quest and understands its three components: clearing the winery itself, disrupting the Yester Hill ritual, and confronting Baba Lysaga in Berez
- **Severity: blocking** — The party knows Davian Martikov and his family are wereravens and potential allies with intelligence about the region
- **Severity: warning** — If the party negotiates poorly or insults Davian in the process of accepting, he will provide the minimum required information and will not extend any additional Martikov resources

## When It Goes Wrong

If the party refuses the quest, Davian accepts the refusal without argument. But the winery remains closed, the wine shipments to Vallaki and Krezk remain disrupted, and the towns they visit will be operating without that comfort. The social temperature of Barovia's settlements will be measurably colder.

If the party accepts but then enters the winery without addressing Yester Hill first, they will clear the building only to have a tree blight arrive from Yester Hill while they are still inside, trapping them between the external threat and whatever they have already fought.

## World Change

The winery quest is active. The three gem locations are known. The Martikovs are established as contacts and as potential intelligence assets. The party has connected their presence in the Barovia Valley to a specific, practical task with clear success conditions — a rarity in a land where most goals are defined by what cannot be changed.

## Connections

Follows from: `scene.departure-to-vallaki`

Leads to: `scene.yester-hill-ritual`, `scene.ruins-of-berez-approach`

Objects involved: `object.winery-gems` (the three seeds whose recovery is the entire purpose of the quest)

Rules in effect: `rule.eternal-curse` (the winery and its wine are one of the few things that functions as a counterweight to the curse's pressure on the Barovian population)
