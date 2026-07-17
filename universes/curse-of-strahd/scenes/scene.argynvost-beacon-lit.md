```json
{
  "id": "scene.argynvost-beacon-lit",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "primary_character": "character.adventuring-party",
  "location": "location.argynvostholt",
  "object": "object.strahd-dominion",
  "scene_type": ["resolution", "happy-path"],
  "prominence": "major",
  "pass_threshold": 1.0,
  "preconditions": [
    {
      "source": "scene.dragon-skull-quest",
      "outcome": "dragon-skull-recovered"
    }
  ],
  "world_change": [
    {
      "id": "beacon-lit",
      "description": "Argynvost's spirit rises from the restored skull and transforms into a brilliant silver beacon visible across all of Barovia — from Vallaki, Krezk, Berez, Old Bonegrinder, Van Richten's Tower, and the werewolf den",
      "outcome_type": "signal"
    },
    {
      "id": "revenants-at-rest",
      "description": "Vladimir Horngaard and all the knights of the Order of the Silver Dragon lay down their arms and rest — their centuries of vigil is over; their corpses remain but their spirits are finally released",
      "outcome_type": "state-change"
    },
    {
      "id": "condition-dragon-skull-restored",
      "description": "condition.dragon-skull-restored is now true — the beacon stands as visible proof that Strahd can be opposed",
      "outcome_type": "state-change"
    }
  ],
  "tags": [
    "curse-of-strahd",
    "argynvostholt",
    "beacon",
    "hope",
    "mercy"
  ],
  "expected_outcomes": [
    {
      "id": "scene.argynvost-beacon-lit/o1",
      "outcome": "Skull placed in Q16 → beacon ignites at Q53 → visible signal across Barovia"
    },
    {
      "id": "scene.argynvost-beacon-lit/o2",
      "outcome": "All revenants lay to rest; Vladimir finally at peace"
    },
    {
      "id": "scene.argynvost-beacon-lit/o3",
      "outcome": "condition.dragon-skull-restored is set true, enabling downstream story effects"
    }
  ],
  "connections": {
    "follows_from": [
      "scene.dragon-skull-quest"
    ],
    "contrasts_with": [],
    "rules_in_effect": []
  },
  "secondary_characters": [
    "character.vladimir-horngaard"
  ],
  "character_state": {
    "emotional": "resolute",
    "expectation": "The party places Argynvost's skull in the mausoleum (area Q16) — they know from Argynvostholt's lore what should happen, but knowing does not make the silence before it happens easier to bear",
    "fear": "That centuries of accumulated grief cannot be undone by a single act, that Vladimir's curse is too set to release, that the beacon will not come"
  },
  "character_state_after": {
    "emotional": "awestruck",
    "shift": "When the dragon's spirit rises and the tower blazes silver, the party sees for the first time in this campaign what hope looks like from the outside — not the private stubborn hope of individuals holding on, but a signal that the rest of Barovia can see. Vladimir collapses. His war is over. The silence that follows is the cleanest thing the party will experience in Barovia."
  }
}
```

# Scene: Argynvost's Beacon Lit

The dragon skull retrieved from Castle Ravenloft is returned to the mausoleum beneath Argynvostholt (area Q16). As soon as it is placed in its proper resting place, Argynvost's spirit stirs. The energy begins in the mausoleum and rises through the mansion to the beacon tower (area Q53). The broken glass of the tower ignites with silver light — not fire, but the luminescence of a dragon spirit ascending.

Visible across all of Barovia — from Vallaki to Krezk to the ruins of Berez — the beacon shines for the first time in four hundred years.

Below in the mansion, the revenants stop mid-motion. Vladimir Horngaard, who has organized four centuries of undeath around the certainty that Strahd must suffer, finds his purpose dissolved. The hatred that sustained him is no longer load-bearing. He and his knights sink to their knees, and then they stop moving entirely. Their corpses remain, armored and still, but the terrible animation is gone. The Order of the Silver Dragon has finally completed its vigil.

## Setup

- The party has recovered Argynvost's skull from Castle Ravenloft (outcome of the assault arc)
- They return to Argynvostholt and descend to the mausoleum (Q16)
- Vladimir Horngaard may be present; he will not attack — something in him has already shifted when the skull crosses the threshold

## Expected Outcomes

- Skull placed in Q16 → beacon ignites at Q53 → visible signal across Barovia
- All revenants lay to rest; Vladimir finally at peace
- condition.dragon-skull-restored is set true, enabling downstream story effects

## When It Goes Wrong

- Vladimir intercepts the party before they reach the mausoleum — his grief makes a final attempt to prevent the ending he both needs and fears
- The skull is damaged during retrieval from Ravenloft; the beacon is dimmer, or partial — a warning that even acts of mercy can be incomplete
