```json
{
  "id": "scene.festival-of-blazing-sun",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "primary_character": "character.adventuring-party",
  "location": "location.vallaki",
  "object": "object.festival-of-blazing-sun",
  "scene_type": ["threshold", "resolution", "happy-path"],
  "prominence": "major",
  "pass_threshold": 0.85,
  "preconditions": [
    "The party is in Vallaki during the festival period and has participated in festival preparations"
  ],
  "world_change": [
    {
      "id": "festival-outcome",
      "description": "The festival has concluded \u2014 either reinforcing the Baron's authority or collapsing into disruption that opens the door to political change"
    },
    {
      "id": "baron-authority-intact",
      "description": "The festival proceeded as planned and the Baron's rule over Vallaki holds (grounds: prose \u2014 'the Baron surveys the turnout and declares the festival a success... Life in Vallaki continues')",
      "outcome_type": "state-change"
    },
    {
      "id": "baron-deposed-wachter-rules",
      "description": "The festival fractured, the Baron was taken into custody, and Lady Wachter assumed control of Vallaki (grounds: prose \u2014 'Her people take the Baron into custody before he can escalate... Lady Wachter rules')",
      "outcome_type": "state-change"
    }
  ],
  "secondary_characters": [
    "character.baron-vallakovich"
  ],
  "character_state": {
    "emotional": "watchful",
    "expectation": "The party has prepared for this; they know what they want the festival to produce and have made their choices leading up to it",
    "fear": "That the festival's outcome will be more chaotic than planned, regardless of which direction the chaos runs"
  },
  "character_state_after": {
    "emotional": "unsettled",
    "shift": "Vallaki has changed \u2014 either the Baron's grip has tightened or it has broken \u2014 and the town that exists now is different from the one the party entered"
  },
  "expected_outcomes": [
    {
      "id": "scene.festival-of-blazing-sun/o1",
      "outcome": "The festival concludes with a definitive outcome: either the Baron's authority is intact or it has been broken"
    },
    {
      "id": "scene.festival-of-blazing-sun/o2",
      "outcome": "Vallaki's political future is determined by the festival's outcome"
    },
    {
      "id": "scene.festival-of-blazing-sun/o3",
      "outcome": "The party's role in the festival's outcome is visible to everyone in the square \u2014 there is no neutral position here, and everyone in Vallaki now knows where the party stood"
    }
  ],
  "connections": {
    "follows_from": [
      "scene.festival-preparations",
      "scene.wachter-offers-alliance"
    ],
    "leads_to": [
      "scene.party-imprisoned-in-vallaki"
    ],
    "contrasts_with": [],
    "rules_in_effect": [
      "rule.eternal-curse"
    ]
  },
  "tags": [
    "curse-of-strahd",
    "vallaki",
    "festival",
    "resolution",
    "political",
    "baron"
  ]
}
```

# Scene: The Festival of the Blazing Sun

## Setup

The Festival of the Blazing Sun is held in the town square. It is mandatory. The entire population of Vallaki is present, which means that all of the threads the party has been managing — Lady Wachter's faction, Father Lucian, the bones situation, Van Richten's presence in town, the Baron's guards — are all in the same place at the same time. The square is decorated with the prescribed materials. Children are in position. The icon — a large sun symbol carried in procession — is ready.

The Baron is present, in his finest clothes, with an expression of determined joy that has been practiced into something indistinguishable from sincerity.

It is raining.

## The Interaction

The Festival of the Blazing Sun proceeds in one of two ways depending on everything that has come before.

If the party has supported the Baron and the bones have been returned and Lady Wachter's faction has not been activated, the festival proceeds as planned. It is a wet, slightly dispiriting affair conducted with absolute public commitment, because the alternative to commitment is the stockade. The Baron gives a speech. The icon is carried. The singing is performed. At the end, the Baron surveys the turnout and declares the festival a success. Nothing breaks Strahd's curse. The Baron announces the next festival's date. Life in Vallaki continues.

If the party has activated Lady Wachter's faction and the preparations have been undermined, the festival begins as scheduled and then fractures. It might be the wet weather pushing the icon's sun symbol to collapse mid-procession. It might be a public refusal to sing. It might be a fight in the square that the guards cannot contain. The Baron attempts to enforce order and the enforcement itself becomes the thing that breaks the moment — nobody in Vallaki is going to fight hard for mandatory happiness when the façade is already down.

In the second path, Lady Wachter moves quickly. Her people take the Baron into custody before he can escalate. The town guard splinters between those who follow the Baron and those who have been waiting for this. The festival ground becomes the political transition point for Vallaki.

In both cases, the party is central. Their choices have led here. The festival outcome is the sum of everything they have done in Vallaki.

## Expected Outcomes

- **Severity: blocking** — The festival concludes with a definitive outcome: either the Baron's authority is intact or it has been broken
- **Severity: blocking** — Vallaki's political future is determined by the festival's outcome
- **Severity: warning** — The party's role in the festival's outcome is visible to everyone in the square — there is no neutral position here, and everyone in Vallaki now knows where the party stood

## When It Goes Wrong

If the party attempts to cause maximum chaos without a plan for what comes next, the festival does break — but the aftermath is disorganized. Lady Wachter moves to fill the vacuum, but without the party's coordinated support, the transition is messier and bloodier than it needed to be.

If the bones were not returned to the church before the festival, vampire spawn enter the church during the gathering. This turns the political disruption into a crisis. The spawn must be dealt with. People die. The Baron's failure to maintain safety — even while insisting on mandatory positivity — becomes undeniable.

If the party does nothing, the festival proceeds and the Baron's grip continues. Lady Wachter's window of opportunity closes. The party has opted out of Vallaki's political future, which is a choice with its own downstream consequences.

## World Change

Vallaki's political structure has been resolved. Either the Baron continues or he has been removed and Lady Wachter rules. `condition.vallaki-political-crisis` is the confirmed world state — the crisis has either been navigated to a resolution or left to fester. The party can now move forward from Vallaki with clarity about what they have left behind.

Condition produced: `condition.vallaki-political-crisis`

## Connections

Follows from: `scene.festival-preparations`, `scene.wachter-offers-alliance`

Leads to: `scene.party-imprisoned-in-vallaki` (if the Baron wins or the party is caught in the disruption)

Objects involved: `object.festival-of-blazing-sun` (the festival apparatus is the culminating expression of the Baron's rule)

Rules in effect: `rule.eternal-curse` (the festival's failure to break the curse is the Baron's fundamental problem, regardless of outcome)
