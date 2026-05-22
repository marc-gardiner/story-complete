```json
{
  "id": "location.castle-ravenloft-entrance",
  "type": "location",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "spine_function": "acquisition",
  "tags": ["curse-of-strahd", "castle-ravenloft", "threshold"]
}
```

# Location: Castle Ravenloft — The Entrance and Outer Defenses

## What This Place Is

The drawbridge, portcullis, outer walls, and gatehouse of Castle Ravenloft, together with the approach road across the chasm. This is the point of commitment: the bridge can be crossed, the gates can be entered, but doing so means surrendering the option of retreat. The castle's outer defenses are not the hardest part — they are the threshold that makes everything that follows real.

The gates are almost always open. This is intentional. Strahd does not need to keep people out; he prefers to let them in and deal with them on his terms. An open gate is more unsettling than a closed one.

## The Atmosphere

The approach to the entrance crosses a narrow stone bridge over a sheer drop into darkness. Wind moves through the chasm below. The castle walls above are close enough to feel like they are leaning inward. Gargoyles on the parapets are indistinguishable from statues until they move. The gates themselves are ironbound oak, massive, and silent. They offer no resistance.

## What Is Present Here

The drawbridge and chasm. The portcullis — retracted, waiting. Animated suits of armor that serve as a passive garrison. The gatehouse room where visitors are assessed by whatever Strahd has stationed there. The elevator mechanism beyond the outer doors that provides access to the castle's upper levels.

## How You Arrive

By traveling the road from Barovia's valley floor up the cliffside path to the castle. The path is unambiguous — there is only one road to Castle Ravenloft, and it was built for exactly this purpose.

## How You Leave

Through the same entrance — if the castle permits it. The outer defenses are not designed to trap people at this threshold; they are designed to ensure that anything interesting enough to have arrived is noted and assessed. Leaving is structurally possible. Whether the castle's master allows it is a separate question.

## Connections

```json
{
  "reached_from": ["location.barovia-realm"],
  "leads_to": ["location.castle-ravenloft"],
  "characters_who_visit": [
    "character.adventuring-party",
    "character.rahadin"
  ],
  "objects_present": [
    "object.strahd-dominion",
    "object.castle-ravenloft-keys"
  ],
  "rules_in_effect": [
    "rule.strahd-dominion",
    "rule.servants-of-strahd",
    "rule.eternal-curse"
  ]
}
```
