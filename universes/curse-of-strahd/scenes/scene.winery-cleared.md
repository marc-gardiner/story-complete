```json
{
  "id": "scene.winery-cleared",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "primary_character": "character.adventuring-party",
  "location": "location.wizard-of-wines",
  "object": "object.winery-gems",
  "scene_type": ["resolution", "happy-path"],
  "prominence": "major",
  "pass_threshold": 0.85,
  "preconditions": [
    {
      "source": "scene.winery-quest-start",
      "outcome": "winery-quest-accepted"
    }
  ],
  "world_change": [
    {
      "id": "winery-liberated",
      "description": "The Wizard of Wines is clear of druids; the Martikovs can return; wine production can resume with recovered gems"
    }
  ],
  "secondary_characters": [
    "character.davian-martikov"
  ],
  "character_state": {
    "emotional": "satisfied",
    "expectation": "A task completed; the winery clear; the Martikovs able to come home",
    "fear": "That the victory feels too small — that clearing a winery and returning wine production to a doomed land is an insufficient use of whatever time they have"
  },
  "character_state_after": {
    "emotional": "grounded",
    "shift": "The winery restoration is proof that things in Barovia can be fixed — small things, practical things; the party needed that proof more than they knew"
  },
  "expected_outcomes": [
    {
      "id": "scene.winery-cleared/o1",
      "outcome": "The winery is cleared of druids and blights; condition.winery-restored is established"
    },
    {
      "id": "scene.winery-cleared/o2",
      "outcome": "The Martikov family has returned to their home; Davian's goodwill is confirmed; the wereravens are available as regional intelligence assets going forward"
    },
    {
      "id": "scene.winery-cleared/o3",
      "outcome": "If only two of the three gems were recovered, the winery resumes at reduced capacity; Davian will note this without complaint, but the shortfall affects the Barovian settlements that depend on the wine shipments"
    }
  ],
  "connections": {
    "follows_from": [
      "scene.yester-hill-ritual",
      "scene.baba-lysaga-confrontation"
    ],
    "leads_to": [],
    "contrasts_with": [],
    "rules_in_effect": [
      "rule.eternal-curse",
      "rule.servants-of-strahd"
    ]
  },
  "tags": ["curse-of-strahd", "wizard-of-wines", "davian-martikov", "wereravens", "resolution", "winery-gems", "winery-restored"]
}
```

# Scene: The Winery Restored

## Setup

The druids inside the Wizard of Wines winery are the last obstacle. The party has come from Yester Hill, from Berez, or both — carrying the gems they recovered and the wear of what it took to get them. The winery building itself is not a fortress; it is a working facility with large storage areas and wooden equipment and smells of old wine and crushed fruit beneath the more recent smells of blight-rot and druid occupation.

The wereravens watch from the tree line as the party enters. They will not intervene in the fight, but they are watching. Davian Martikov stands at the road's edge with his arms folded, measuring.

## The Interaction

The druids inside the winery are defending a space they understand to be sacred, which makes them more dangerous than their numbers suggest. The vine blights that accompany them know the layout of the storage areas and will use the stacked barrels and wooden vats as cover. The fight moves through the building — into the fermentation room, past the equipment, through the cold cellar.

The gem that was brought here for storage — the third one, kept in the building rather than at Yester Hill or Berez — is in the cellar. A druid arch-speaker guards it, and the arch-speaker has had time to prepare.

When the last druid falls, the winery goes quiet in a particular way — the silence of a space that has been claimed back. The vine blights wither once the arch-speaker is dead. The smell of rot begins to thin. In the storage areas, the Martikov family's wine stocks are largely intact, protected by the barrels' own weight and the druids' interest in the facility rather than its contents.

Davian walks in through the main door before the party has finished checking the cellar. He surveys the space without speaking. When he turns to the party, he does not say thank you — he says "good." Coming from Davian Martikov, this is considerable. His family follows him in from the tree line, shifting from bird to human form as they cross the threshold.

With two or three gems restored to their places in the vineyard, the winery can produce again. Not at full capacity, not immediately — but the cycle is restarted.

## Expected Outcomes

- **Severity: blocking** — The winery is cleared of druids and blights; condition.winery-restored is established
- **Severity: blocking** — The Martikov family has returned to their home; Davian's goodwill is confirmed; the wereravens are available as regional intelligence assets going forward
- **Severity: warning** — If only two of the three gems were recovered, the winery resumes at reduced capacity; Davian will note this without complaint, but the shortfall affects the Barovian settlements that depend on the wine shipments

## When It Goes Wrong

If the party arrives at the winery without having cleared Yester Hill first, they find the interior clear but must then respond to the tree blight approaching from the east. Fighting outside the winery, against a creature of that size, before they have rested, is a significantly harder version of an already hard fight.

If the party loses the gem from the cellar during the fight — if a retreating druid carries it out and disappears into the woods — the winery restoration is incomplete, and the Martikovs will need to send scouts to recover it before the cycle can restart.

## World Change

The Wizard of Wines is operational. The wereravens are home. The condition `condition.winery-restored` is established, which activates the wine shipments to Vallaki and Krezk and measurably improves the social environment in both settlements. The party has demonstrated, in a concrete and visible way, that something in Barovia can be put right.

## Connections

Follows from: `scene.yester-hill-ritual`, `scene.baba-lysaga-confrontation`

Objects involved: `object.winery-gems` (all three gems restored to the vineyard, completing the circuit)

Rules in effect: `rule.eternal-curse` (the winery's restoration is a small but real act against the curse's tendency to grind everything down), `rule.servants-of-strahd`
