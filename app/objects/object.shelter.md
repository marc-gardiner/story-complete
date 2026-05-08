```json
{
  "id": "object.shelter",
  "type": "object",
  "version": "1.0",
  "status": "active",
  "owned_by": "story-team",
  "tags": ["three-little-pigs", "poc", "fiction"],
  "material_strength_scale": {
    "straw": 1,
    "sticks": 2,
    "brick": 5
  },
  "connections": {
    "scenes": [
      "scene.wolf-challenges-straw-house",
      "scene.wolf-challenges-stick-house",
      "scene.wolf-challenges-brick-house"
    ],
    "rules": ["rule.structural-integrity"],
    "depends_on": []
  }
}
```

# Object: Shelter

## What This Does

A shelter is a structure that separates inhabitants from external threats by maintaining physical integrity under load. The shelter's capability is singular: it either holds against a given force, or it does not. The `material_strength` of the shelter versus the `breath_load` of the threat is the only variable that matters.

The `material_strength_scale` establishes the capability range:

| Material | Strength |
|---|---|
| Straw | `{{self.material_strength_scale.straw}}` |
| Sticks | `{{self.material_strength_scale.sticks}}` |
| Brick | `{{self.material_strength_scale.brick}}` |

A shelter with `material_strength >= threat.breath_load + 1` holds. Everything else fails.

## What It Does Not Do

A shelter does not make the inhabitants invisible. It does not prevent the wolf from arriving. It does not give the inhabitants time — the wolf's arrival is immediate once triggered. A shelter's only function is physical resistance to the applied load.

A shelter also does not recover. Once a shelter fails (`structural_status` transitions to `collapsed`), it cannot be repaired within the scope of this story. The inhabitants must move.

## What It Depends On

Nothing. The shelter is the foundation, not a capability built on top of another capability. Its only governance is `{{connections.rules.0}}`.

## Connections

- Scenes that exercise this object:
  - `{{connections.scenes.0}}` — straw variant; expected to fail
  - `{{connections.scenes.1}}` — stick variant; expected to fail
  - `{{connections.scenes.2}}` — brick variant; expected to hold
- Rule that governs this object: `{{connections.rules.0}}`

The three scenes are the primary `contrasts_with` cluster in this constellation: same object, same threat, same rule, three different material inputs, three different outcomes. The object is the constant; the `material_strength` is the variable being tested across scenes.
