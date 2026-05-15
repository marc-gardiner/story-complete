```json
{
  "id": "object.curse-boundary",
  "type": "object",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "tags": ["curse-of-strahd", "fundamental-constraint"],
  "outcomes": {
    "barovia-entered": "The party has crossed the supernatural boundary and entered Barovia",
    "escape-impossible": "Any attempt to leave Barovia results in the party being turned around and returned inside",
    "curse-broken": "Strahd's curse has been broken and the boundary has been shattered"
  },
  "connections": {
    "scenes": [
      "scene.entering-svalich-woods",
      "scene.strahd-redeemed"
    ],
    "rules": ["rule.eternal-curse"]
  }
}
```

# Object: The Curse Boundary

## What It Is

The supernatural threshold between the normal world and Barovia—a barrier of mist and cursed magic that imprisons Strahd and all who enter his domain. It is both a prison and a punishment.

## What It Does

The boundary prevents escape. Any attempt to leave Barovia (through the Svalich Woods or by any other means) results in the traveler being turned around and deposited back inside. There is no escape except through confronting Strahd directly or breaking the curse.

## How It's Tested

Every time a character attempts to leave Barovia, the boundary is tested. It is the primary constraint that forces the party to confront Strahd rather than flee.

## How It Changes

The boundary is unbreakable except by Strahd's will. When Strahd is defeated or redeemed, the curse breaks and the boundary dissipates.

## Connections

Scenes that exercise it:
- `scene.entering-svalich-woods`
- `scene.strahd-redeemed` (boundary transforms when curse transforms)

Rules that govern it: `rule.eternal-curse`
