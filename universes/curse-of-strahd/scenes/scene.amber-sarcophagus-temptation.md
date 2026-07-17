```json
{
  "id": "scene.amber-sarcophagus-temptation",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "primary_character": "character.adventuring-party",
  "location": "location.amber-temple",
  "object": "object.amber-sarcophagus",
  "scene_type": "standard",
  "prominence": "major",
  "pass_threshold": 0.85,
  "preconditions": [
    {
      "source": "scene.amber-temple-entry",
      "outcome": "amber-temple-entered"
    }
  ],
  "world_change": [
    {
      "id": "dark-gift-offered",
      "description": "A dark vestige has offered a gift; the party member has accepted or refused; the choice shapes their character's arc permanently"
    }
  ],
  "secondary_characters": [],
  "character_state": {
    "emotional": "tempted",
    "expectation": "The power is real, the cost is real — the question is whether the cost becomes real immediately or later, and the vestige is very comfortable with later",
    "fear": "That accepting means becoming something they will not recognize; that refusing means failing when the power would have saved someone"
  },
  "character_state_after": {
    "emotional": "altered",
    "shift": "Whether accepted or refused, the encounter with the vestige has changed something — the party member who stood at that sarcophagus now knows exactly what they are willing to trade, and that knowledge is not comfortable"
  },
  "expected_outcomes": [
    {
      "id": "scene.amber-sarcophagus-temptation/o1",
      "outcome": "A party member has had direct contact with a vestige and received a genuine offer of a dark gift; the decision has been made and its consequences are now in motion"
    },
    {
      "id": "scene.amber-sarcophagus-temptation/o2",
      "outcome": "The nature of the gift and the cost are established as facts about this party member's future; the arc does not resolve inside the Temple"
    },
    {
      "id": "scene.amber-sarcophagus-temptation/o3",
      "outcome": "If more than one party member approached a sarcophagus and accepted a gift, the combined cost will compound — the Temple does not limit how many gifts it distributes, only how much each one costs"
    }
  ],
  "connections": {
    "follows_from": [
      "scene.amber-temple-entry"
    ],
    "leads_to": [
      "scene.amber-temple-escape"
    ],
    "contrasts_with": [],
    "rules_in_effect": [
      "rule.dark-powers-corruption",
      "rule.darkness-eternal"
    ]
  },
  "tags": ["curse-of-strahd", "amber-temple", "dark-vestiges", "temptation", "moral-choice", "character-arc"]
}
```

# Scene: The Dark Gift

## Setup

The party is deeper in the Temple now — past the entry hall, into the subsidiary chambers where the sarcophagi stand in their alcoves. One of these chambers calls to a specific party member. Not in a way that can be ignored and not in a way that can be explained to the others. A sarcophagus at the far end of the alcove is different from the others — not in appearance, but in the quality of its attention. It is paying attention to this person.

## The Interaction

The party member approaches. The others may follow or may be detained by circumstances — the Temple has a way of distributing attention. But the conversation that happens at this sarcophagus is between the vestige and the person standing in front of it.

The vestige communicates without words — its offer arrives as a complete understanding rather than a statement. It has assessed the party member's particular lack, their particular grief, their particular fear that they are not sufficient for what is coming. It has found the precise shape of what they want.

The gift it offers is real. Not metaphorical power, not a hint of capability — a concrete, measurable, immediate enhancement of something the party member has been wishing were larger. The vestige explains the gift fully. It does not hide the cost. The cost is also real: a physical change, a behavioral compulsion, a slowly expanding hunger for something the party member has never needed before. The transformation is progressive. It will not be complete for weeks or months. But it has begun the moment the gift is accepted.

The vestige waits. It has waited in amber for centuries. It can wait as long as the party member needs to decide.

If the party member accepts: the gift manifests immediately, subtle but present. The cost does not appear yet. The party member knows it is coming. The vestige releases their hand — or where their hand would be — with the satisfaction of a transaction completed.

If the party member refuses: the vestige does not argue. It simply returns to whatever passes for rest in a being trapped in amber for centuries. It does not withdraw the offer. It will still be there on the way out.

The other party members, watching from the alcove entrance or listening to a one-sided account afterward, must decide what they believe about what just happened — and whether the person standing in front of them is still entirely the person they set out with.

## Expected Outcomes

- **Severity: blocking** — A party member has had direct contact with a vestige and received a genuine offer of a dark gift; the decision has been made and its consequences are now in motion
- **Severity: blocking** — The nature of the gift and the cost are established as facts about this party member's future; the arc does not resolve inside the Temple
- **Severity: warning** — If more than one party member approached a sarcophagus and accepted a gift, the combined cost will compound — the Temple does not limit how many gifts it distributes, only how much each one costs

## When It Goes Wrong

If the party member accepts the gift and immediately attempts to leverage it in the Temple — using the new power to fight the Temple's guardians, for instance — the vestige notes this with the quiet satisfaction of a being whose investment is paying returns immediately.

If the party member who refused the gift later witnesses someone else accepting one, they will need to decide whether their refusal still feels like the right choice — or whether it was pride dressed as principle.

## World Change

A dark gift has been offered and accepted or refused. This is a permanent record in the party's arc. The accepting party member is changed in a specific, traceable way. The refusing party member has defined a limit. Either way, the party knows, in concrete terms, what the dark vestiges of the Amber Temple offer and what they take in return. This is the same knowledge that Strahd came here seeking, centuries ago.

## Connections

Follows from: `scene.amber-temple-entry`

Leads to: `scene.amber-temple-escape`

Objects involved: `object.amber-sarcophagus` (the physical medium of the vestige's contact and the source of the gift's transmission)

Rules in effect: `rule.dark-powers-corruption` (the dark gift is the purest expression of how Barovia's dark powers corrupt — by offering something real, at a cost that reveals itself slowly), `rule.darkness-eternal`
