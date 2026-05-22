```json
{
  "id": "object.strahd-dominion",
  "type": "object",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "tags": ["curse-of-strahd", "location-specific-capability"],
  "outcomes": {
    "strahd-aware-of-party": "Strahd has acknowledged the party's presence and claimed them as guests in his domain",
    "castle-domain-active": "Inside Castle Ravenloft, Strahd's dominion over reality is absolute and unopposed"
  },
  "connections": {
    "scenes": [
      "scene.strahd-first-invitation",
      "scene.navigating-the-castle",
      "scene.confronting-strahd",
      "scene.entering-castle-ravenloft",
      "scene.strahd-redeemed"
    ],
    "rules": ["rule.strahd-dominion"]
  }
}
```

# Object: Strahd's Dominion

## What It Is

Strahd's absolute control over Barovia and particularly over Castle Ravenloft. It is his will imposed on reality—magic that reshapes the world to match his desires.

## What It Does

Outside Castle Ravenloft, Strahd's dominion is pervasive but subtle—servants act as his eyes, rules constrain the parties' movement. Inside the castle, his dominion is active and absolute: he reshapes the architecture, manipulates space, controls magical effects, and bends the laws of reality to defend his home.

## Why It Matters

Strahd's dominion is the primary challenge inside Castle Ravenloft. Characters cannot win through normal means—they must acquire the artifacts to counteract his power, or they must confront him directly and overcome his will through force of spirit and destiny.

## How It Changes

Strahd's dominion is unbreakable while he lives. When he is defeated, his dominion ends—the castle becomes merely stone and mortar again. When he is redeemed, his dominion softens but does not wholly vanish.

## Connections

Scenes that exercise it:
- `scene.strahd-first-invitation` (Strahd extends his attention to the party)
- `scene.navigating-the-castle` (Strahd actively opposes the party)
- `scene.confronting-strahd` (Strahd's dominion reaches its peak, opposing the party's victory)

Rules that govern it: `rule.strahd-dominion`
