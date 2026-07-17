```json
{
  "id": "scene.werewolf-den-infiltration",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "primary_character": "character.adventuring-party",
  "location": "location.werewolf-den",
  "object": "object.silver-weapons",
  "scene_type": "standard",
  "prominence": "major",
  "pass_threshold": 0.85,
  "preconditions": [
    "The party knows children are being held by werewolves in the mountain den",
    "The party has silver weapons or other means to harm lycanthropes"
  ],
  "world_change": [
    {
      "id": "werewolf-den-resolved",
      "description": "The captive children's fate is decided; Kiril's pack is defeated, avoided, or bargained with; the lycanthropy threat in Barovia is addressed"
    }
  ],
  "secondary_characters": [
    "character.kiril-stoyanovich"
  ],
  "character_state": {
    "emotional": "grim",
    "expectation": "A den means a contained space, confined opponents, the possibility of stealth \u2014 if the approach is managed well, the children can be freed before Kiril knows the party is there",
    "fear": "That the den is not as contained as it looks; that the pack has numbers and the party does not; that silver weapons will not be enough"
  },
  "character_state_after": {
    "emotional": "exhausted",
    "shift": "The den is resolved, but werewolves in Barovia are not simply monsters \u2014 they are people who were cursed, and the party has had to make decisions about that distinction under pressure"
  },
  "expected_outcomes": [
    {
      "id": "scene.werewolf-den-infiltration/o1",
      "outcome": "The captive children are freed or their fate is determined by the party's choice during the confrontation"
    },
    {
      "id": "scene.werewolf-den-infiltration/o2",
      "outcome": "Kiril Stoyanovich is defeated, bargained with, or driven off; the werewolf pack's immediate operations are disrupted"
    },
    {
      "id": "scene.werewolf-den-infiltration/o3",
      "outcome": "Any party member bitten during the fight who is not treated within three days is at risk of the lycanthropic curse; this is a complication that does not resolve itself"
    }
  ],
  "connections": {
    "follows_from": [
      "scene.departure-to-vallaki"
    ],
    "leads_to": [],
    "contrasts_with": [],
    "rules_in_effect": [
      "rule.werewolf-curse-transmission",
      "rule.servants-of-strahd",
      "rule.darkness-eternal"
    ]
  },
  "tags": [
    "curse-of-strahd",
    "werewolf-den",
    "kiril-stoyanovich",
    "lycanthropy",
    "silver-weapons",
    "children",
    "rescue"
  ]
}
```

# Scene: The Werewolf Den

## Setup

The den is a cave complex in the cliffs near Krezk, accessible through an entrance partially obscured by undergrowth and the bones of large animals. The pack uses it as a base, a meeting place, and a place to keep the things they do not want the rest of Barovia to see. The children they hold here were taken from the surrounding settlements — young enough to be transformed before their personalities are fully formed, which is how the pack sustains itself in a land where willing converts are rare.

The party hears the children before they see them: sounds from a deeper chamber, the particular quality of scared quiet.

## The Interaction

Kiril Stoyanovich leads this pack. He is not a subtle man — he earned his position through force and maintains it the same way, and his approach to the party's intrusion will be direct once he knows about it. The question is how long before he knows.

The den has multiple chambers. The entrance cave opens to a main gathering space where pack members sleep, eat, and process their kills. A side passage leads to the chamber where the children are held — a cage of iron bars and old timber, secured with chains. Another passage leads deeper to where Kiril sleeps.

The approach matters. A party that moves quietly through the entrance cave while most of the pack is absent — hunting, running patrols of the nearby woods — has time to reach the children before Kiril is alerted. A party that is heard or smelled on the way in will find the main cave hostile and Kiril already moving.

Kiril fights in hybrid form and expects the party to have silver — the existence of Van Richten's Guide and its knowledge about werewolves is not a secret in Barovia. He is fast, he hits hard, and he knows the cave's geometry better than any newcomer. But he is not a tactical thinker; he is a fighter, and fighters can be outmanoeuvred.

The children's release is mechanically simple — the cage locks are not complex — but evacuating them through the cave while Kiril's pack responds is the real challenge. The children cannot fight. Some cannot run well. They will need to be guided, and guiding them takes party members away from the fight.

A third path exists: if the party has leverage over Kiril — if they know something about his position in the pack, his relationship to Strahd, or the pack member who would replace him if he fell — a conversation is possible. Kiril does not respect weakness, but he respects power, and a party that has demonstrated sufficient force may be able to negotiate the children's release rather than fighting for it. He will demand something in return. What he demands depends on what he needs.

## Expected Outcomes

- **Severity: blocking** — The captive children are freed or their fate is determined by the party's choice during the confrontation
- **Severity: blocking** — Kiril Stoyanovich is defeated, bargained with, or driven off; the werewolf pack's immediate operations are disrupted
- **Severity: warning** — Any party member bitten during the fight who is not treated within three days is at risk of the lycanthropic curse; this is a complication that does not resolve itself

## When It Goes Wrong

If the party triggers the full pack response before reaching the children, they will need to fight through the main cave while also protecting the evacuation path. This is a multi-objective combat in a confined space — survivable, but costly.

If a party member is bitten and the party does not acknowledge the risk, they may find that a companion begins behaving differently as the lunar cycle progresses. Barovia does not offer a convenient cure, though the Abbot at Krezk has the capability to treat lycanthropy if approached correctly.

If the party kills Kiril but leaves the pack intact under new leadership, the lycanthropic threat in the Vallaki region does not end — it merely pauses while the pack reorganises.

## World Change

The werewolf den is resolved. The children's fate is fixed. The lycanthropy threat in the Barovia Valley is addressed to whatever degree the party managed. Kiril Stoyanovich — one of Strahd's more useful servants in the forests — is defeated, driven off, or bargained into a particular posture. The silver weapons the party brought here have proved their value, and their absence from the party's inventory is now notable.

## Connections

Follows from: `scene.departure-to-vallaki`

Objects involved: `object.silver-weapons` (the practical prerequisite for the fight — non-silver weapons are ineffective against werewolves in full form)

Rules in effect: `rule.werewolf-curse-transmission` (the bite is a mechanism with its own rules, and those rules do not care about the party's timeline), `rule.servants-of-strahd` (Kiril operates in Strahd's forests under implicit sanction — he does Strahd's work without receiving direct orders), `rule.darkness-eternal`
