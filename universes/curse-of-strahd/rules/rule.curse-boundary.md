```json
{
  "id": "rule.curse-boundary",
  "type": "rule",
  "version": "1.0",
  "status": "active",
  "category": "physics",
  "owned_by": "curse-of-strahd",
  "assertion": "The supernatural mist surrounding Barovia constitutes a one-way threshold. Entry through the Svalich Woods is irreversible by normal means. Any attempt to depart Barovia before the curse is broken results in the traveler being turned around and deposited back inside the realm.",
  "applies_to": ["object.barovia-roads"],
  "review_frequency": "on-world-change",
  "mitigation": "The boundary can only be dissolved by defeating Strahd or by a redemptive act that transforms the curse at its source.",
  "tags": ["curse-of-strahd", "fundamental-rule", "boundary"]
}
```

# Rule: The Curse Boundary

## The Assertion

The Svalich Woods are the visible edge of a supernatural prison. Barovia is not a geographic region — it is a cursed pocket of reality sealed by the Dark Powers as punishment for Strahd's pact. The mist that swallows travelers entering the woods is the physical manifestation of this seal. Entry is effortless. Exit is impossible.

## The Physics

The boundary operates below the level of magic. Dimension Door, Teleportation, Plane Shift, and mundane retreat all fail the same way: the traveler emerges somewhere inside Barovia, generally close to where they began their escape attempt. The mist does not harm — it simply redirects. It is patient and indifferent.

This rule governs two distinct phenomena:
1. **Entry** — Travelers approaching through the Svalich Woods are drawn into Barovia without understanding what is happening. The crossing is experienced as walking through ordinary (if eerie) forest; the moment of no-return passes without ceremony.
2. **Entrapment** — Any subsequent attempt to retrace that path or find another exit loops back into the realm. The geography of Barovia has no edge that can be reached.

## The Consequence

Characters who enter Barovia are bound there until the curse is broken. This transforms every decision inside the realm — there is no fallback plan, no strategic retreat, no rescue coming from outside. The party must solve the problem from within.

## When It's Tested

Every time a character attempts to leave Barovia by any means. Every time the party considers escape as a strategy. Every time a clever workaround (flying above the mists, burrowing beneath the earth, magical transit) is attempted.

## How the World Responds

The mist simply returns the traveler. There is no resistance to resist, no guardian to fight, no spell to counter. The rule does not argue — it redirects. Spending resources fighting the boundary is spending resources on nothing.

## Connections

```json
{
  "applies_to": ["object.barovia-roads"],
  "referenced_by_scenes": [
    "scene.entering-svalich-woods",
    "scene.svalich-woods-exhausted"
  ]
}
```
