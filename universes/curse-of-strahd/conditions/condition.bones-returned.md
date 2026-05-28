```json
{
  "id": "condition.bones-returned",
  "type": "condition",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "assertion": "The bones of Saint Andral have been returned to their proper place beneath St. Andral's Church, restoring its consecrated protection.",
  "satisfied_by": ["scene.bones-returned-to-church"],
  "tags": ["curse-of-strahd", "vallaki", "st-andrals-church"]
}
```

# Condition: Bones Returned

## What This State Means

The bones of Saint Andral are back in their niche beneath the altar. Father Lucian has replaced them with his own hands, offering whatever prayers are appropriate to the occasion. The church is consecrated again. Undead cannot enter. Whatever threat was building outside the doors — and while the bones were gone, that threat was real and patient — has been turned away.

For Ireena, if she is sheltering at the church, this condition means the sanctuary is genuine again. For the party, it means a reliably safe location in Vallaki that does not depend on a political situation or a friendly NPC's goodwill. For Father Lucian, it means the restoration of the only thing he has ever been able to offer his congregation: a place that the dark cannot enter uninvited.

This is a small victory. Barovia does not produce large ones easily. But it is a real victory, with real stakes, and the people of Vallaki will feel it — even if most of them never know the bones were missing.

## How It Is Reached

The party must locate the stolen bones — tracked to Henrik van der Voort's coffin-maker workshop through investigation in Vallaki — confront whatever resistance has been placed around them, and return the bones to Father Lucian. The scenes that produce this condition have not yet been authored.

## How It Is Broken

The bones can be stolen again. As long as the conspiracy that removed them the first time remains unaddressed — as long as Strahd's agents in Vallaki are operational — the church is vulnerable to a repeat theft. `condition.bones-stolen` reverses this condition if the bones are removed from their niche a second time.

## Connections

```json
{
  "satisfied_by": [],
  "violated_by": [],
  "required_by": []
}
```
