```json
{
  "id": "scene.party-imprisoned-in-vallaki",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "primary_character": "character.adventuring-party",
  "location": "location.vallaki-stockade",
  "object": "object.festival-of-blazing-sun",
  "scene_type": "standard",
  "prominence": "moderate",
  "pass_threshold": 0.85,
  "preconditions": [
    {
      "source": "scene.festival-of-blazing-sun",
      "outcome": "baron-authority-intact"
    }
  ],
  "world_change": [
    {
      "id": "imprisoned-in-vallaki",
      "description": "The party is imprisoned in the Vallaki stockade; escape or rescue is now the immediate challenge"
    }
  ],
  "secondary_characters": [
    "character.baron-vallakovich"
  ],
  "character_state": {
    "emotional": "furious",
    "expectation": "The party did not expect the arrest — or expected it and could not avoid it — and is now in a situation that their resources and planning did not account for",
    "fear": "That they will be here long enough for the larger mission to be compromised, and that getting out will require burning bridges they cannot afford to burn"
  },
  "character_state_after": {
    "emotional": "calculating",
    "shift": "The party is out of the stockade by the end of this scene, one way or another, but how they got out will have shaped their remaining relationships in Vallaki"
  },
  "expected_outcomes": [
    {
      "id": "scene.party-imprisoned-in-vallaki/o1",
      "outcome": "The party escapes or is released from the Vallaki stockade"
    },
    {
      "id": "scene.party-imprisoned-in-vallaki/o2",
      "outcome": "The party's exit from the stockade — whether through escape, negotiation, or Lady Wachter's intervention — has a defined political character that shapes their remaining reputation in Vallaki"
    },
    {
      "id": "scene.party-imprisoned-in-vallaki/o3",
      "outcome": "The party has gathered at least one useful piece of information or made one useful contact during their time in the stockade"
    }
  ],
  "connections": {
    "follows_from": [
      "scene.festival-of-blazing-sun"
    ],
    "leads_to": [
      "scene.departure-to-vallaki"
    ],
    "contrasts_with": [],
    "rules_in_effect": [
      "rule.eternal-curse"
    ]
  },
  "tags": ["curse-of-strahd", "vallaki", "stockade", "imprisonment", "escape", "political"]
}
```

# Scene: Imprisoned in Vallaki

## Setup

The Vallaki stockade is a stone building near the Baron's mansion. It is not a sophisticated prison — it was built for holding people for a few days, not for long-term confinement, and it shows. The cells are damp and cold. The lock is heavy. The guards are rotated twice a day. There is a window that is high and small and faces the back of the building.

The party is here because the Baron's guards decided the festival disruption — or the party's visible role in it, or a prior infraction that has been waiting for justification — warranted immediate arrest. The Baron has not come to speak with them personally. He has sent a message that they will remain here until he has time to determine whether they are malicious agents of unhappiness or merely enthusiastically misguided. In Vallaki, this distinction matters.

## The Interaction

The stockade forces a pause that the party did not want. They have time to talk to each other, to assess their options, and to discover whether their various allies have noticed their absence.

The options for getting out are real and varied. Physical escape is possible — the stockade was not built to hold people with the kind of resources adventurers typically carry, and a creative party will find the window, a distracted guard, or a structural weakness. The question is whether a physical escape burns their remaining credibility in Vallaki completely.

Negotiation is also possible. If Lady Wachter is an ally, her people know the party is here and will be working on the problem. If Father Lucian is an ally, he can apply social pressure through the church. If neither faction is active, the party will need to negotiate directly with the Baron — who will release them if they publicly recant any festival disruption and commit to visible festival participation going forward. He is not being malicious. He genuinely believes this is the right outcome.

The stockade also contains other prisoners — Vallaki residents who have committed the crime of visible unhappiness at some point. Brief conversations with them provide a ground-level view of the Baron's governance that the formal meeting could not. Some of these prisoners have been here for weeks. Some are past caring. One or two are quietly, precisely furious, and have been waiting for someone useful to end up in the cell next to them.

The party's arrest has created a political situation outside: the town is watching to see what the Baron does. If the party is powerful enough to matter and the Baron overplays his hand, the arrest itself may accelerate the political shift that Lady Wachter has been cultivating.

## Expected Outcomes

- **Severity: blocking** — The party escapes or is released from the Vallaki stockade
- **Severity: blocking** — The party's exit from the stockade — whether through escape, negotiation, or Lady Wachter's intervention — has a defined political character that shapes their remaining reputation in Vallaki
- **Severity: warning** — The party has gathered at least one useful piece of information or made one useful contact during their time in the stockade

## When It Goes Wrong

If the party escapes violently — fighting through the guards — they are wanted criminals in Vallaki for any remaining time they spend in town. All formal resources (the church as sanctuary is the exception) are closed to them. They can still operate, but they must do it quietly and quickly.

If the party is in the stockade when an external threat materializes — vampire spawn testing the church's reconsecration, for instance — they will hear it from the stockade and be unable to respond. This scenario is available if the bones were never returned and the party ends up here anyway.

If the Baron himself comes to the stockade, the conversation is the most direct available with him. He is not irrational in private. He is a man who has been carrying an impossible burden for years and who responds to genuine acknowledgment of that with something approaching openness. The party will not change his mind about the festivals, but they can leave the conversation with the Baron's grudging respect rather than his enmity.

## World Change

The party is free. Vallaki's political landscape has been further shaped by the circumstances of their release. Either the Baron has been embarrassed into a softer position, or Lady Wachter has executed her move while the party was conveniently inside a cell with deniable involvement, or the party has escaped and Vallaki is now a place they cannot return to without risk. All paths lead out of Vallaki and toward the next phase of the larger mission.

## Connections

Follows from: `scene.festival-of-blazing-sun`

Leads to: `scene.departure-to-vallaki`

Objects involved: `object.festival-of-blazing-sun` (the festival is the stated reason for the arrest)

Rules in effect: `rule.eternal-curse` (the stockade is a product of Vallaki's specific response to the eternal curse — the Baron's mandatory positivity as a coping mechanism gone wrong)
