```json
{
  "id": "scene.bones-of-st-andral-stolen",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "primary_character": "character.adventuring-party",
  "location": "location.st-andrals-church",
  "object": "object.st-andrals-bones",
  "scene_type": "threshold",
  "prominence": "major",
  "pass_threshold": 0.85,
  "preconditions": [
    "The party has entered Vallaki and visited St. Andral's Church"
  ],
  "world_change": [
    {
      "id": "bones-stolen",
      "description": "St. Andral's bones are gone; the church is no longer consecrated sanctuary and vampire spawn can now enter freely"
    }
  ],
  "secondary_characters": [
    "character.father-lucian-petrovich",
    "character.milivoj"
  ],
  "character_state": {
    "emotional": "hopeful",
    "expectation": "The party enters the church expecting a sanctuary \u2014 the one kind of place in Barovia where the darkness reliably cannot reach",
    "fear": "That even the sacred spaces in Barovia are not what they should be"
  },
  "character_state_after": {
    "emotional": "alarmed",
    "shift": "The sanctuary the party was counting on does not currently exist, and the window for restoring it is closing"
  },
  "expected_outcomes": [
    {
      "id": "scene.bones-of-st-andral-stolen/o1",
      "outcome": "The party learns that St. Andral's bones have been stolen and the church has lost its consecration"
    },
    {
      "id": "scene.bones-of-st-andral-stolen/o2",
      "outcome": "The party has a lead on the bones' location: Milivoj as the source of the breach, and the coffin maker's shop as the likely destination"
    },
    {
      "id": "scene.bones-of-st-andral-stolen/o3",
      "outcome": "The time constraint is real \u2014 the bones must be recovered before the Festival of the Blazing Sun, or the festival becomes a killing ground"
    }
  ],
  "connections": {
    "follows_from": [
      "scene.vallaki-arrival"
    ],
    "leads_to": [
      "scene.bones-recovered"
    ],
    "contrasts_with": [],
    "rules_in_effect": [
      "rule.vampire-uninvited-entry"
    ]
  },
  "tags": [
    "curse-of-strahd",
    "vallaki",
    "st-andrals",
    "bones",
    "threshold",
    "vampire"
  ]
}
```

# Scene: The Bones of St. Andral — Stolen

## Setup

St. Andral's Church is the only place in Vallaki where the atmosphere is different from the enforced cheerfulness of the streets. Inside, it is quiet in a genuine way rather than a suppressed way. Candles burn. The architecture of old faith is present in the stone and the worn pews. Father Lucian Petrovich, the priest, is a careful man — capable, unhurried, the kind of cleric who has been doing this long enough to have thought through every aspect of his vocation.

He is also, when the party enters, very obviously managing a crisis.

## The Interaction

Father Lucian's distress is visible but controlled. He greets the party with the professionalism of a man who has decided that only professionalism is going to get him through the next several hours, and then he tells them what has happened.

St. Andral's Church has been consecrated for generations because of the bones of the saint, interred beneath the altar. The bones are the source of the church's sacred protection. They are the reason that vampires and undead cannot enter the building. They are also, as of this morning, gone.

Someone took them. They were accessed through the crypt, which shows signs of entry — pried stones, fresh scratches. Father Lucian has a suspect in mind: he had told only one person outside the church about the bones' specific location and purpose, a gravedigger named Milivoj who has been behaving strangely for weeks. He believes Milivoj sold the information, or was coerced into providing it, to someone in the coffin maker's shop.

What Father Lucian needs is simple in outline and complicated in execution: the bones must be returned before the festival. If vampire spawn enter the church during the festival — while it is full of people — the casualties will be catastrophic.

He does not know how much time they have. He believes it is measured in days rather than weeks.

## Expected Outcomes

- **Severity: blocking** — The party learns that St. Andral's bones have been stolen and the church has lost its consecration
- **Severity: blocking** — The party has a lead on the bones' location: Milivoj as the source of the breach, and the coffin maker's shop as the likely destination
- **Severity: warning** — The time constraint is real — the bones must be recovered before the Festival of the Blazing Sun, or the festival becomes a killing ground

## When It Goes Wrong

If the party delays investigating and goes to the coffin maker's shop after the festival has begun, they will find vampire spawn have already moved into position. The church is unprotected. If the festival proceeds, the spawn will enter during the gathering. The body count will be high and the Baron's authority will be shattered — which opens different political paths but at terrible cost.

If the party goes to Father Lucian too early — before the theft has occurred — they will receive a warm welcome but no quest hook. The bones are still there. This is fine. This scene triggers when the party first visits the church after arriving in Vallaki.

If the party pressures Father Lucian to go to the Baron with this information, he explains that he cannot. The Baron will interpret stolen holy relics as evidence of insufficient positivity in his town, and the resulting response will be to arrest Father Lucian for mismanagement of public morale. He asks the party to be discreet.

## World Change

The party now has an active, time-bounded quest in Vallaki. St. Andral's Church — the one guaranteed safe space in the town — is currently no safer than a barn. The bones exist somewhere in Vallaki, likely in the coffin maker's shop, guarded by whatever Strahd's servants positioned there.

Condition produced: `condition.bones-stolen`

## Connections

Follows from: `scene.vallaki-arrival`

Leads to: `scene.bones-recovered`

Objects involved: `object.st-andrals-bones` (the relics that consecrate the church)

Rules in effect: `rule.vampire-uninvited-entry` (consecrated ground normally prevents vampire entry; the absence of the bones removes this protection)
