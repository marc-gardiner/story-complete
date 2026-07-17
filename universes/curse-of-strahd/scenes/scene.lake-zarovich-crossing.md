```json
{
  "id": "scene.lake-zarovich-crossing",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "primary_character": "character.adventuring-party",
  "location": "location.lake-zarovich",
  "object": "object.barovia-roads",
  "scene_type": ["threshold", "interlude"],
  "prominence": "minor",
  "pass_threshold": 0.75,
  "preconditions": [
    "The party is in the Vallaki area and needs to cross the lake to reach Van Richten's Tower"
  ],
  "world_change": [
    {
      "id": "lake-crossed",
      "description": "The party has crossed Lake Zarovich and is approaching the tower on the far shore"
    }
  ],
  "secondary_characters": [],
  "character_state": {
    "emotional": "wary",
    "expectation": "A straightforward crossing \u2014 the lake is still and the tower is visible on the far side",
    "fear": "That nothing in Barovia is ever as straightforward as it looks; that the dark water hides something"
  },
  "character_state_after": {
    "emotional": "tense",
    "shift": "The crossing has passed without catastrophe, but the silence of the lake has left something behind \u2014 a sense of being observed from below, or from the grey sky, or from nowhere in particular"
  },
  "expected_outcomes": [
    {
      "id": "scene.lake-zarovich-crossing/o1",
      "outcome": "The party has successfully crossed the lake and reached the far shore near Van Richten's Tower"
    },
    {
      "id": "scene.lake-zarovich-crossing/o2",
      "outcome": "Any party member who trailed a hand or foot in the water during the crossing must make note of it; what lives in the lake is patient, not absent"
    }
  ],
  "connections": {
    "follows_from": [
      "scene.searching-for-van-richten"
    ],
    "leads_to": [
      "scene.van-richten-first-contact"
    ],
    "contrasts_with": [],
    "rules_in_effect": [
      "rule.darkness-eternal",
      "rule.mists-imprisonment"
    ]
  },
  "tags": [
    "curse-of-strahd",
    "lake-zarovich",
    "travel",
    "interlude",
    "atmosphere"
  ]
}
```

# Scene: Crossing Lake Zarovich

## Setup

Lake Zarovich lies at the foot of the valley like a mirror that has forgotten what it is supposed to reflect. The water is black and still. Van Richten's Tower is visible on the far shore — a blunt stone column rising from the treeline, its windows dark. A rowboat is pulled up on this bank, old but sound, its oars still shipped. Someone left it here for a reason or forgot it for a reason. Either way, it is the fastest route across.

## The Interaction

The crossing takes half an hour. There is no wind. The oars dip and the water folds aside without a sound. The false sky above Barovia presses down on the surface of the lake, and the reflection it makes is its own kind of vertigo — grey above, grey below, the party suspended in between.

Halfway across, the party may notice movement under the surface. It may be a trick of the light. The shapes, if they are shapes, do not rise. Whatever lives in Lake Zarovich has its own rules about when it surfaces and when it does not, and today is apparently not the day.

The far shore grows closer. The tower resolves from a silhouette into a structure — stones fitted without mortar in the old style, a door at the base, a platform at the top. No lights. No smoke. No sign that it is occupied, and no sign that it is not.

The party beaches the rowboat and steps ashore. The tree line is close. The tower is closer. Whatever happens next happens here, on this shore, with the lake behind them and no easy retreat.

## Expected Outcomes

- **Severity: blocking** — The party has successfully crossed the lake and reached the far shore near Van Richten's Tower
- **Severity: warning** — Any party member who trailed a hand or foot in the water during the crossing must make note of it; what lives in the lake is patient, not absent

## When It Goes Wrong

If the party delays on the water — stops rowing, argues, lingers — the shapes beneath the surface grow more distinct. A creature from the lake may surface, and the rowboat is not a defensible position. The party will need to move fast or fight in the worst possible circumstances.

If the rowboat is damaged or destroyed during the crossing, the party is now on the far shore with no easy way back. The walk around the lake is long and passes through territory that is actively hostile after dark.

## World Change

The crossing is a small act with significant consequence: the party is now on the near side of Van Richten's Tower, committed. The lake is behind them. Whatever they find in the tower — whether Van Richten is there, whether the tower is safe — they will have to resolve before they can return to the main road.

## Connections

Follows from: `scene.searching-for-van-richten`

Leads to: `scene.van-richten-first-contact`

Objects involved: `object.barovia-roads` (the lake is a feature of Barovia's constrained geography — a terrain obstacle that funnels movement and creates commitment)

Rules in effect: `rule.darkness-eternal` (the lake is part of Barovia's oppressive landscape, which presses on the party even in moments of transition), `rule.mists-imprisonment`
