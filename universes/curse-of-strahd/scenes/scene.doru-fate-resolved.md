```json
{
  "id": "scene.doru-fate-resolved",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "primary_character": "character.adventuring-party",
  "location": "location.village-of-barovia",
  "object": "object.village-settlement",
  "scene_type": ["resolution", "happy-path"],
  "prominence": "major",
  "pass_threshold": 0.7,
  "preconditions": [
    {
      "source": "scene.doru-confrontation",
      "outcome": "doru-resolved"
    }
  ],
  "world_change": [
    {
      "id": "doru-fate-decided",
      "description": "Doru has been destroyed or released — his father's long vigil in the church basement is over",
      "outcome_type": "signal"
    },
    {
      "id": "doru-slain",
      "description": "The party destroyed Doru in the church basement (grounds: prose — 'They can destroy him, which may be mercy or may be murder depending on how much of him is still in there')",
      "outcome_type": "state-change"
    },
    {
      "id": "doru-spared",
      "description": "The party left Doru imprisoned and starving rather than destroying him (grounds: prose — 'They can leave him to continue starving, which is what his father has been doing'; 'the party departs with him still imprisoned')",
      "outcome_type": "state-change"
    },
    {
      "id": "doru-released",
      "description": "The party released Doru and he escaped into the village as a running threat (grounds: When It Goes Wrong — 'The party chose to release Doru and he escaped into the village — a running threat that follows the party')",
      "outcome_type": "state-change"
    },
    {
      "id": "donavich-arc-closed",
      "description": "Father Donavich's arc reaches its end: grief acknowledged, prayer resumed or abandoned, the church no longer a prison",
      "outcome_type": "state-change"
    },
    {
      "id": "party-carries-the-weight",
      "description": "The party departs Barovia's village understanding what it costs to fight here — Doru's fate follows them toward Tser Pool",
      "outcome_type": "state-change"
    }
  ],
  "tags": [
    "curse-of-strahd",
    "village-of-barovia",
    "faith",
    "consequence"
  ],
  "expected_outcomes": [
    {
      "id": "scene.doru-fate-resolved/o1",
      "outcome": "Doru's fate is finalized — destroyed, or the party departs with him still imprisoned"
    },
    {
      "id": "scene.doru-fate-resolved/o2",
      "outcome": "Father Donavich receives whatever closure the party's choice allows him"
    },
    {
      "id": "scene.doru-fate-resolved/o3",
      "outcome": "The party has direction: Tser Pool and Madam Eva"
    }
  ],
  "connections": {
    "follows_from": [
      "scene.doru-confrontation"
    ],
    "contrasts_with": [],
    "rules_in_effect": []
  },
  "secondary_characters": [
    "character.doru",
    "character.father-donavich"
  ],
  "character_state": {
    "emotional": "resolute",
    "expectation": "The party returns from the church basement carrying the decision they made about Doru — whether they destroyed him or simply walked away, the outcome of that choice is now Father Donavich's to absorb",
    "fear": "That there was no right answer, and the wrong one will haunt them; that Father Donavich's grief is too broken to be helped by anything they can do"
  },
  "character_state_after": {
    "emotional": "heavy",
    "shift": "The church is quieter when they leave it. Whether Donavich weeps or prays or simply stares at the floor, something has ended here — the party steps back into the fog of Barovia's roads knowing they have just made the first irreversible decision of the campaign"
  }
}
```

# Scene: Doru's Fate Resolved

The confrontation in the church basement does not end with a clean moral victory. Doru is what Strahd made him — a vampire spawn wearing a young man's face — and the party's options are not good ones. They can destroy him, which may be mercy or may be murder depending on how much of him is still in there. They can leave him to continue starving, which is what his father has been doing. They can try to reason with him, which will fail on any night he has not eaten.

Whatever they choose, they climb back up to Father Donavich. If they destroyed Doru, the priest collapses into the grief he has been holding at arm's length for months. If they left him, the priest continues to pray. Either way, he tells them something useful before they go: Ireena should be taken to Krezk, or perhaps Vallaki — somewhere with walls. He does not say this with hope. He says it with the practicality of a man who has stopped expecting hope and is doing what he can.

The road to Tser Pool and Madam Eva waits to the north.

## Setup

- Father Donavich is in the nave, praying or waiting
- Doru is in the church basement, either destroyed (from the previous scene) or still locked there
- The party must resolve their interaction with the priest before departing

## Expected Outcomes

- Doru's fate is finalized — destroyed, or the party departs with him still imprisoned
- Father Donavich receives whatever closure the party's choice allows him
- The party has direction: Tser Pool and Madam Eva

## When It Goes Wrong

- The party chose to release Doru and he escaped into the village — a running threat that follows the party
- Donavich, in despair, refuses to help or speak with the party after his son is destroyed
- The party lingers too long and Strahd's attention turns toward the church
