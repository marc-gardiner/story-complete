```json
{
  "id": "scene.yester-hill-ritual",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "primary_character": "character.adventuring-party",
  "location": "location.yester-hill",
  "object": "object.winery-gems",
  "scene_type": "standard",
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
      "id": "yester-hill-resolved",
      "description": "The druid ritual is disrupted or completed; the winery gem is recovered or lost to the blights"
    }
  ],
  "secondary_characters": [],
  "character_state": {
    "emotional": "urgent",
    "expectation": "The ritual is already underway — the party is working against a clock, not just against opponents",
    "fear": "That they are too late; that the gem will be consumed by the ritual before they can interrupt it"
  },
  "character_state_after": {
    "emotional": "spent",
    "shift": "The hill has been cleared or the ritual completed, and either way Yester Hill has left marks — on the party's resources, on the land, and on their understanding of how Strahd's influence operates through proxies who do not even know they are serving him"
  },
  "expected_outcomes": [
    {
      "id": "scene.yester-hill-ritual/o1",
      "outcome": "The druid ritual is resolved — either disrupted by the party or completed, with corresponding consequences for the winery gem and the Wizard of Wines"
    },
    {
      "id": "scene.yester-hill-ritual/o2",
      "outcome": "The party knows whether the gem was recovered intact, recovered damaged, or lost to the blight's formation"
    },
    {
      "id": "scene.yester-hill-ritual/o3",
      "outcome": "If the party disrupted the ritual but did not destroy the standing stones, the druids will attempt to restart the ritual at the next dark of the moon"
    }
  ],
  "connections": {
    "follows_from": [
      "scene.winery-quest-start"
    ],
    "leads_to": [
      "scene.winery-cleared"
    ],
    "contrasts_with": [],
    "rules_in_effect": [
      "rule.servants-of-strahd",
      "rule.darkness-eternal"
    ]
  },
  "tags": ["curse-of-strahd", "yester-hill", "druids", "blights", "winery-gems", "ritual"]
}
```

# Scene: The Druid Ritual at Yester Hill

## Setup

Yester Hill rises from the forest south of the Wizard of Wines, a bare prominence ringed with standing stones and crowned with an enormous effigy of twisted vines. The effigy is vaguely human-shaped and as tall as a house. It is also pulsing with something that is not quite light. Around its base, druids move in circles, and the circles are getting smaller. From the centre of the effigy, something is being drawn upward — a faint luminescence that any party member with knowledge of magic would recognize as a life force being consumed.

The gem is inside the effigy. The ritual is already in progress.

## The Interaction

The druids of Yester Hill are not sane in the conventional sense. They follow the ancient rites of the land, and the land of Barovia has been twisted by centuries of darkness until its rites are indistinguishable from Strahd's will. They believe they are honouring the old ways. They are building Strahd a new weapon.

The effigy is being animated — the gem's power used to create a tree blight of enormous size and ferocity. When completed, this blight will move on the Wizard of Wines and destroy it. The druids do not question why the land's will and Strahd's convenience so often align.

The party must interrupt the ritual before it completes. This means fighting through the ring of druids and their vine blight attendants while also damaging the effigy enough to disrupt the channelling. The effigy itself is not yet animate, but it is not entirely passive either — the partially-formed blight within it will lash out if the structure is attacked.

The standing stones around the hill's perimeter amplify the ritual magic, and destroying them will slow the channelling — giving the party more time and reducing the power of the blights defending the druids. There are five stones. Each one destroyed buys a few rounds.

If the party reaches the centre of the effigy and disrupts the gem's connection to the ritual, the effigy collapses. The druids scatter when their focus is broken — they are fanatics, not soldiers, and without the ritual to anchor them, they lose cohesion. The gem falls to the ground, cracked but usable.

If the party does not reach the gem in time, the effigy completes its transformation. The resulting tree blight is enormous, mobile, and immediately turns toward the winery.

## Expected Outcomes

- **Severity: blocking** — The druid ritual is resolved — either disrupted by the party or completed, with corresponding consequences for the winery gem and the Wizard of Wines
- **Severity: blocking** — The party knows whether the gem was recovered intact, recovered damaged, or lost to the blight's formation
- **Severity: warning** — If the party disrupted the ritual but did not destroy the standing stones, the druids will attempt to restart the ritual at the next dark of the moon

## When It Goes Wrong

If the party arrives at Yester Hill without knowing the ritual is already in progress, they may waste precious time on reconnaissance. The druids will complete their work while the party is still trying to understand what they are looking at.

If the party attacks the effigy directly rather than the druids and the stones, they accelerate the ritual — the gem's power surges when threatened, speeding the animation rather than slowing it.

## World Change

The druid threat to the Wizard of Wines is resolved or escalated. If the ritual was disrupted, the winery gem is in the party's hands and the druids have lost their primary focus point. If the ritual completed, the party has a tree blight to deal with before the winery can be considered safe.

## Connections

Follows from: `scene.winery-quest-start`

Leads to: `scene.winery-cleared`

Objects involved: `object.winery-gems` (the specific gem inside the effigy and the reason the druids chose Yester Hill for this ritual)

Rules in effect: `rule.servants-of-strahd` (the druids believe they serve the land; the land serves Strahd; the recursive loyalty chain is invisible to everyone in it), `rule.darkness-eternal`
