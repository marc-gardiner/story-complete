```json
{
  "id": "scene.bones-returned-to-church",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "primary_character": "character.adventuring-party",
  "location": "location.st-andrals-church",
  "object": "object.st-andrals-bones",
  "scene_type": ["resolution", "happy-path"],
  "prominence": "major",
  "pass_threshold": 0.85,
  "preconditions": [
    {
      "source": "scene.bones-recovered",
      "outcome": "bones-in-hand"
    }
  ],
  "world_change": [
    {
      "id": "church-reconsecrated",
      "description": "St. Andral's Church is once again consecrated ground, safe from undead entry"
    }
  ],
  "secondary_characters": [
    "character.father-lucian-petrovich"
  ],
  "character_state": {
    "emotional": "determined",
    "expectation": "The party expects to return the bones and have the church's protection restored immediately",
    "fear": "That they will arrive too late — that the festival has already begun, or that vampire spawn are already inside"
  },
  "character_state_after": {
    "emotional": "relieved",
    "shift": "The church is safe. They did the thing that needed doing, and it worked. In Barovia, this is enough to feel genuinely significant"
  },
  "expected_outcomes": [
    {
      "id": "scene.bones-returned-to-church/o1",
      "outcome": "The bones are returned to their crypt and St. Andral's Church regains its consecration as protected sacred ground"
    },
    {
      "id": "scene.bones-returned-to-church/o2",
      "outcome": "Father Lucian becomes a reliable ally and the church becomes a safe resting place for the party"
    },
    {
      "id": "scene.bones-returned-to-church/o3",
      "outcome": "The party receives the implicit prompt that whoever orchestrated the theft is still unidentified, and this may connect to larger forces operating in Vallaki"
    }
  ],
  "connections": {
    "follows_from": [
      "scene.bones-recovered"
    ],
    "leads_to": [
      "scene.festival-of-blazing-sun"
    ],
    "contrasts_with": [],
    "rules_in_effect": [
      "rule.vampire-uninvited-entry"
    ]
  },
  "tags": ["curse-of-strahd", "vallaki", "st-andrals", "resolution", "consecration", "sanctuary"]
}
```

# Scene: The Bones Returned

## Setup

The party arrives at St. Andral's Church carrying what Father Lucian has been praying about for days. The church is quiet — the same candles, the same worn stone — but the quality of the quiet is different now. The absence of the bones' power is something that people sensitive to such things can feel as a gap, a missing note in a chord. Father Lucian is present. He has barely left.

## The Interaction

Father Lucian sees the wrapped bundle in the party's hands before he sees their faces. He goes very still for a moment — the stillness of someone who has been preparing for the worst and has just been told the worst is not coming. He crosses the church in a few quick steps and takes the bundle with both hands, careful as someone receiving something irreplaceable, because it is.

He verifies the bones by touch and by prayer — a brief, private moment where he bows his head and the candles in the church seem to brighten, though the party may disagree about whether that actually happened. Then he carries the bones to the altar and descends to the crypt to return them to their proper resting place.

When he comes back up, the change is perceptible. The church feels different — the same way a room feels different after the window that was allowing a draft has been closed. Solid. Held. Safe.

Father Lucian thanks the party with the directness of a man who knows what he is thanking them for and does not want to reduce it to politeness. He is specific: he names what they have prevented, what the festival would have looked like if the spawn had entered the church at full capacity, how many of the town's children attend this church. He is not demonstrative about this. He simply wants them to know that what they did was not a small thing.

He offers what he has: shelter in the church for as long as they need it, his prayers (which, unlike Father Donavich's, still have some purchase), and his discretion about everything he knows. He also mentions, carefully, that whoever arranged for the bones to be stolen had access to information that should have been known only within the church. The network that reached into St. Andral's to execute this plan is still out there.

## Expected Outcomes

- **Severity: blocking** — The bones are returned to their crypt and St. Andral's Church regains its consecration as protected sacred ground
- **Severity: blocking** — Father Lucian becomes a reliable ally and the church becomes a safe resting place for the party
- **Severity: warning** — The party receives the implicit prompt that whoever orchestrated the theft is still unidentified, and this may connect to larger forces operating in Vallaki

## When It Goes Wrong

If the party returns the bones after the festival has already begun and vampire spawn have entered the church, they arrive to a crisis rather than a resolution. The spawn must be cleared from the consecrated ground — which is possible, but under pressure and with witnesses. The reconsecration still happens, but Father Lucian must perform it while the party defends him, and the festival outside will hear the noise.

If the party keeps the bones for tactical purposes — intending to use consecrated ground strategically later — Father Lucian will ask for them with increasing urgency. The church remains vulnerable during the delay, and the party must weigh their tactical interest against the immediate danger to the town.

## World Change

St. Andral's Church is consecrated once more. `condition.bones-returned` is produced. The party has a sanctuary in Vallaki — a real one, not just walls. Father Lucian is now an ally. The threat to the festival, which was the most immediate danger in Vallaki, has been removed.

Condition produced: `condition.bones-returned`

## Connections

Follows from: `scene.bones-recovered`

Leads to: `scene.festival-of-blazing-sun`

Objects involved: `object.st-andrals-bones` (the relics, now restored)

Rules in effect: `rule.vampire-uninvited-entry` (the reconsecration restores the rule's protective effect — undead cannot enter without invitation)
