```json
{
  "id": "scene.bones-recovered",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "primary_character": "character.adventuring-party",
  "location": "location.coffin-makers-shop",
  "object": "object.st-andrals-bones",
  "scene_type": "resolution",
  "prominence": "major",
  "pass_threshold": 0.85,
  "preconditions": [
    {
      "source": "scene.bones-of-st-andral-stolen",
      "outcome": "bones-stolen"
    }
  ],
  "world_change": [
    {
      "id": "bones-in-hand",
      "description": "The party has retrieved the bones of St. Andral from the coffin maker's shop and can return them to the church"
    }
  ],
  "secondary_characters": [],
  "character_state": {
    "emotional": "determined",
    "expectation": "The party expects to find the bones guarded by servants of Strahd and to have to fight their way to them",
    "fear": "That the coffin maker's shop is more heavily fortified than it appears, or that the bones have already been moved"
  },
  "character_state_after": {
    "emotional": "grim-satisfaction",
    "shift": "The party retrieved the bones, but the cost was real — the coffin maker's shop was a nest, and clearing it was not clean work"
  },
  "expected_outcomes": [
    {
      "id": "scene.bones-recovered/o1",
      "outcome": "The party retrieves the bones of St. Andral from the coffin maker's shop"
    },
    {
      "id": "scene.bones-recovered/o2",
      "outcome": "The party neutralizes or bypasses the vampire spawn guarding the bones"
    },
    {
      "id": "scene.bones-recovered/o3",
      "outcome": "Henrik van der Voort survives the encounter — his testimony about who hired him to store the bones could be significant for the Vallaki political situation"
    }
  ],
  "connections": {
    "follows_from": [
      "scene.bones-of-st-andral-stolen"
    ],
    "leads_to": [
      "scene.bones-returned-to-church"
    ],
    "contrasts_with": [],
    "rules_in_effect": [
      "rule.servants-of-strahd",
      "rule.vampire-uninvited-entry"
    ]
  },
  "tags": ["curse-of-strahd", "vallaki", "coffin-makers-shop", "bones", "combat", "vampire"]
}
```

# Scene: Recovering the Bones

## Setup

Henrik van der Voort's coffin maker's shop occupies a narrow building on a quiet street in Vallaki. From the outside, it is exactly what it purports to be: a workshop for the construction of coffins, a trade that has been doing steady business in this land for a long time. The sign is plain. The windows are small and shuttered. Nothing about it, from the street, suggests anything other than a moderately successful craftsman's workplace.

Inside, it is a different matter.

## The Interaction

The coffin maker himself — a frightened, gaunt man who has clearly not been sleeping — can be encountered before the party searches the building. Henrik did not know what he was getting into when he agreed to store a crate for a well-paying client. He knows now. He has been living with the knowledge, and with what lives in his upper floor, for days. He is not hostile to the party. He is simply terrified of what he has been told will happen to him if the crate is moved.

The party must navigate this carefully. Henrik has information — where the crate is, when it was delivered, what the arrangement was — but extracting it requires either a show of force he finds more persuasive than his existing fear, or a more patient approach that acknowledges his genuine terror. He is not a villain. He is a small man who made a bad decision for money and has been trapped in it ever since.

The bones are in the upper floor of the shop, stored inside one of Henrik's coffins in a crate. The upper floor is also occupied by vampire spawn — Strahd's servants who were placed there to guard the bones and to ensure the church remains vulnerable. They are dormant during the day but fully alert at night. The party's timing matters.

If the party enters at night or creates noise that draws the spawn, the fight happens in a confined space — narrow stairs, low ceilings, coffins as cover. The spawn are not the most powerful undead in Barovia but they are fast and hungry and they are on their ground.

The bones themselves, once found, are unmistakable. They are old, carefully preserved, wrapped in cloth that still carries the residue of old consecration. The party will know them when they find them.

## Expected Outcomes

- **Severity: blocking** — The party retrieves the bones of St. Andral from the coffin maker's shop
- **Severity: blocking** — The party neutralizes or bypasses the vampire spawn guarding the bones
- **Severity: warning** — Henrik van der Voort survives the encounter — his testimony about who hired him to store the bones could be significant for the Vallaki political situation

## When It Goes Wrong

If the party enters the coffin maker's shop at night without preparation, the spawn are at full capacity and have the initiative. One or more party members going down in this encounter is a real possibility. The bones are still retrievable, but the cost is higher.

If the party kills Henrik during the confrontation, they lose the information about who hired him. This is a loose thread that does not block the main quest but leaves a question open about who in Vallaki has the connections to arrange a favor from Strahd's servants.

If the party cannot locate the bones on a first pass — fails the relevant search — they may need to return, potentially after nightfall, which changes the difficulty significantly.

## World Change

The bones are now in the party's possession. The coffin maker's shop has been cleared of Strahd's servants, or at least made less hospitable to them. The party has physical possession of what the church needs to restore its consecration. The return trip is the remaining step.

## Connections

Follows from: `scene.bones-of-st-andral-stolen`

Leads to: `scene.bones-returned-to-church`

Objects involved: `object.st-andrals-bones` (the relics themselves), `object.servants-of-strahd` represented through `rule.servants-of-strahd`

Rules in effect: `rule.servants-of-strahd` (the spawn are Strahd's direct agents), `rule.vampire-uninvited-entry` (the spawn's presence in the shop demonstrates what they intend for the church)
