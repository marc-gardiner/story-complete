```json
{
  "id": "scene.kasimir-approaches-party",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "primary_character": "character.adventuring-party",
  "location": "location.vistani-camp-vallaki",
  "object": "object.expert-hunter",
  "scene_type": "standard",
  "prominence": "moderate",
  "pass_threshold": 0.8,
  "preconditions": [
    "The party is in or near Vallaki with enough reputation for Kasimir to approach them"
  ],
  "world_change": [
    {
      "id": "kasimir-alliance-offered",
      "description": "Kasimir has proposed a mutual-aid pact \u2014 he guides the party to the Amber Temple; they help with his resurrection attempt"
    }
  ],
  "secondary_characters": [
    "character.kasimir-velikov"
  ],
  "character_state": {
    "emotional": "wary",
    "expectation": "A dusk elf with a specific agenda \u2014 every new contact in Barovia has one; the question is whether this agenda aligns with the party's",
    "fear": "That Kasimir's resurrection plan will produce something worse than what he started with \u2014 that his grief will make him dangerous"
  },
  "character_state_after": {
    "emotional": "cautiously-hopeful",
    "shift": "Kasimir knows the path to the Amber Temple and is willing to guide them; whatever his motives, the alliance is practically valuable \u2014 and the party has learned to take practical value where they find it in Barovia"
  },
  "expected_outcomes": [
    {
      "id": "scene.kasimir-approaches-party/o1",
      "outcome": "Kasimir's offer is understood; the party knows the terms of the proposed alliance"
    },
    {
      "id": "scene.kasimir-approaches-party/o2",
      "outcome": "The party knows the path to the Amber Temple requires Kasimir's guidance through Tsolenka Pass, and that the alternative route is longer, more dangerous, and less informed"
    },
    {
      "id": "scene.kasimir-approaches-party/o3",
      "outcome": "If the party asks Kasimir directly why Strahd killed Patrina and hears his full account, they will learn that Patrina sought dark power from the Amber Temple herself \u2014 and will need to decide what that means for Kasimir's current plan"
    }
  ],
  "connections": {
    "follows_from": [
      "scene.departure-to-vallaki"
    ],
    "leads_to": [
      "scene.amber-temple-entry"
    ],
    "contrasts_with": [],
    "rules_in_effect": [
      "rule.eternal-curse",
      "rule.darkness-eternal"
    ]
  },
  "tags": [
    "curse-of-strahd",
    "vistani-camp",
    "kasimir-velikov",
    "dusk-elves",
    "amber-temple",
    "social",
    "alliance"
  ]
}
```

# Scene: Kasimir Seeks the Party Out

## Setup

The Vistani camp outside Vallaki is a settled place — colourful wagons, fire smoke, the sound of music that sounds like it is playing from the bottom of something deep. At the camp's edge, set apart from the Vistani caravans with the specific distance of someone who shares a location without sharing a people, there are smaller shelters. The dusk elves. Kasimir's tent is the quietest one.

He is watching when the party arrives at the camp. He waits for the party to settle, or to ask about the camp, or simply to stop moving. Then he approaches.

## The Interaction

Kasimir Velikov is old — not by the casual years of human count, but by the kind of time that has been lived under specific pressure. His face carries it. His eyes are the eyes of someone who has been rehearsing a conversation for decades and is finally having it.

He introduces himself directly. He is dusk elf. He has lived in the Vistani camp outside Vallaki since before any of the current Vistani were born. He survived Strahd — the massacre of the dusk elves — because he was useful as a scholar, and because Strahd does not always kill when killing would eliminate something interesting. Kasimir has spent the centuries since then living with the specific guilt of survival.

His sister Patrina died before the massacre. Strahd killed her — there are different accounts of why, and Kasimir does not offer all of them. What he offers is the goal: the Amber Temple, deep in the Balinok Mountains, accessible through Tsolenka Pass. He knows the way. He has studied the Temple from every source available to him in Barovia's limited libraries. The vestiges there can grant the power to raise the dead. He wants to resurrect Patrina.

He knows the party is heading toward a confrontation with Strahd. He knows the Amber Temple likely holds things they need — dark gifts, yes, but also knowledge, and possibly artifacts useful to their purpose. He is not pretending the alliance is symmetrical; he needs them to help with the resurrection because the Temple's dangers exceed what he can manage alone. He is being honest about this because he has learned that the kind of partnership built on half-truths tends to collapse at the worst possible moment.

He will guide them. He will share everything he knows about the Temple and the pass. In return, he asks for their help when the time comes — not their blessing, not their moral approval, just their presence and their skills during the resurrection attempt.

## Expected Outcomes

- **Severity: blocking** — Kasimir's offer is understood; the party knows the terms of the proposed alliance
- **Severity: blocking** — The party knows the path to the Amber Temple requires Kasimir's guidance through Tsolenka Pass, and that the alternative route is longer, more dangerous, and less informed
- **Severity: warning** — If the party asks Kasimir directly why Strahd killed Patrina and hears his full account, they will learn that Patrina sought dark power from the Amber Temple herself — and will need to decide what that means for Kasimir's current plan

## When It Goes Wrong

If the party refuses Kasimir's offer outright, they lose their most knowledgeable guide to the Amber Temple and Tsolenka Pass. The Temple is still accessible, but the pass is dangerous in ways that Kasimir's knowledge would have mitigated.

If the party accepts but makes clear they will not help with the resurrection, Kasimir guides them to the Temple anyway — he needs to go there regardless. But his cooperation inside the Temple will be transactional rather than invested, and when the moment of the resurrection comes, he will act alone regardless of what the party wants.

## World Change

The path to the Amber Temple is now charted. Kasimir is an active companion with a specific agenda, and the party's relationship to that agenda will shape the Temple's resolution. The alliance is formed on terms that are honest about their limits — which, in Barovia, is the most reliable foundation available.

## Connections

Follows from: `scene.departure-to-vallaki`

Leads to: `scene.amber-temple-entry`

Objects involved: `object.expert-hunter` (Kasimir's knowledge of the pass and the Temple is a form of specialized expertise — local intelligence that cannot be found elsewhere)

Rules in effect: `rule.eternal-curse` (Kasimir's centuries of waiting are the curse made personal — the land keeps him alive and uses that longevity to sustain his grief), `rule.darkness-eternal`
