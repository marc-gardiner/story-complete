```json
{
  "id": "scene.meeting-vladimir-horngaard",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "primary_character": "character.adventuring-party",
  "location": "location.argynvostholt",
  "object": "object.strahd-dominion",
  "scene_type": "standard",
  "prominence": "major",
  "pass_threshold": 0.85,
  "preconditions": [
    {
      "source": "scene.argynvostholt-arrival",
      "outcome": "argynvostholt-entered"
    }
  ],
  "world_change": [
    {
      "id": "horngaard-stance-known",
      "description": "The party understands why Vladimir refuses to light the beacon and what it would take to change his mind — or knows they must work around him"
    }
  ],
  "secondary_characters": [
    "character.vladimir-horngaard"
  ],
  "character_state": {
    "emotional": "determined",
    "expectation": "A leader of the Order who will recognize the party as allies against Strahd and agree to light the beacon",
    "fear": "That Vladimir's grief has made him unreasonable; that the one person who could activate the beacon will not"
  },
  "character_state_after": {
    "emotional": "conflicted",
    "shift": "Vladimir is not wrong that Strahd deserves to suffer — but his method of ensuring that suffering has trapped his own knights as surely as Strahd's curse has trapped Barovia; the party must decide whether to work with him, around him, or in spite of him"
  },
  "expected_outcomes": [
    {
      "id": "scene.meeting-vladimir-horngaard/o1",
      "outcome": "The party understands Vladimir's position and his reasoning; they know the beacon will not be lit with his cooperation"
    },
    {
      "id": "scene.meeting-vladimir-horngaard/o2",
      "outcome": "The party knows that retrieving Argynvost's skull from Ravenloft is the path forward; this is a concrete goal that leads into the castle"
    },
    {
      "id": "scene.meeting-vladimir-horngaard/o3",
      "outcome": "If the party argued with Vladimir in a way he found disrespectful — if they dismissed his grief or treated his vigil as simply an obstacle — the revenants of Argynvostholt will be less cooperative with the party on subsequent visits"
    }
  ],
  "connections": {
    "follows_from": [
      "scene.argynvostholt-arrival"
    ],
    "leads_to": [
      "scene.dragon-skull-quest"
    ],
    "contrasts_with": [],
    "rules_in_effect": [
      "rule.darkness-eternal",
      "rule.eternal-curse"
    ]
  },
  "tags": ["curse-of-strahd", "argynvostholt", "vladimir-horngaard", "order-of-silver-dragon", "social", "moral-choice"]
}
```

# Scene: Vladimir Horngaard

## Setup

Vladimir Horngaard sits in the great hall of Argynvostholt at a table large enough for the Order's full complement, though the chairs around him are empty. He is armoured. He has a sword at his belt. His face is the face of a man who has been dead long enough to forget what being alive felt like, and who would not choose it back. The fire in the hearth burns without warmth.

He does not look up when the party enters. He already knows they are there.

## The Interaction

Vladimir speaks in the voice of someone who has given the same answer many times and has the patience of the undead, which is limitless and cheerless in equal measure.

He knows what the party wants. Word travels in Barovia, even through the dead. They want the beacon lit — the great brazier at Argynvostholt's peak, the signal fire that the Order of the Silver Dragon was supposed to light when Argynvost fell, the beacon that would send the dragon's spirit to the afterlife and release the Order's knights from their vigil. They want to know how to light it. They have perhaps heard that the dragon's skull would need to be returned. They are here to see if he will help.

He will not.

He explains, with the flat certainty of a man who has thought about nothing else for a century, that Strahd must suffer. Not die — Strahd cannot be made to die, he believes, and even if he could, death would be a release. Strahd must be trapped. Trapped in Barovia, trapped in his castle, trapped in his obsession — aware of what he cannot have, unable to escape the land he made into a prison. That is the punishment Vladimir has decided is sufficient. That is what all of this vigil has been for.

Lighting the beacon, Vladimir believes, would end the Order's curse. The knights would pass on. And then there would be nothing left in Barovia that hated Strahd purely, consistently, without hope or agenda. He refuses to give Strahd even that small relief.

The party may argue. They may point out that Strahd uses the Order's presence as evidence that his enemies are trapped just like everyone else. They may note that a dead Order is not hurting Strahd at all. Vladimir has considered these arguments. He finds them insufficient. His grief is older than reason.

There is a path forward that does not require his consent: if the party retrieves Argynvost's skull from Castle Ravenloft and returns it to the beacon, the beacon will light regardless of Vladimir's wishes — the will of the Order's founder is older than Vladimir's.

## Expected Outcomes

- **Severity: blocking** — The party understands Vladimir's position and his reasoning; they know the beacon will not be lit with his cooperation
- **Severity: blocking** — The party knows that retrieving Argynvost's skull from Ravenloft is the path forward; this is a concrete goal that leads into the castle
- **Severity: warning** — If the party argued with Vladimir in a way he found disrespectful — if they dismissed his grief or treated his vigil as simply an obstacle — the revenants of Argynvostholt will be less cooperative with the party on subsequent visits

## When It Goes Wrong

If the party attempts to kill Vladimir in order to take control of the Order's remaining will, they will find him nearly unkillable — he is the most powerful of the revenants, anchored to Argynvostholt by centuries of purpose. They will be driven from the building and gain nothing. The skull quest will still be necessary; they will simply pursue it with no understanding of why.

If the party is convinced by Vladimir's argument — decides he is right, that the vigil serves some purpose, that the beacon should not be lit — they will miss the opportunity to bring Argynvost's spirit to rest and to grant the Order's knights a long-overdue peace.

## World Change

The party now has a concrete mission inside Castle Ravenloft: retrieve the dragon skull. Vladimir's refusal has paradoxically clarified the path forward — the skull bypasses the consent problem entirely. The Order's eventual rest is possible; the party must go to Ravenloft to achieve it.

## Connections

Follows from: `scene.argynvostholt-arrival`

Leads to: `scene.dragon-skull-quest`

Objects involved: `object.strahd-dominion` (the dragon skull is a trophy in Strahd's castle, another item claimed from a conquered enemy)

Rules in effect: `rule.darkness-eternal` (Vladimir persists because Barovia sustains the undead indefinitely; this is the mechanism of both his curse and his vigil), `rule.eternal-curse`
