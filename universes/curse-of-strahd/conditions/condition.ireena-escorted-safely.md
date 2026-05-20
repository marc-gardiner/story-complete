```json
{
  "id": "condition.ireena-escorted-safely",
  "type": "condition",
  "version": "1.0",
  "status": "active",
  "owned_by": "curse-of-strahd",
  "assertion": "Ireena Kolyana has been brought to a place of sanctuary beyond Strahd's immediate reach.",
  "satisfied_by": ["scene.departure-to-vallaki"],
  "tags": ["curse-of-strahd", "ireena", "safety"]
}
```

# Condition: Ireena Escorted Safely

## What This State Means

Ireena Kolyana — the reincarnation of Tatyana, the woman Strahd has pursued across centuries — is no longer in Barovia village, where she is most exposed. She has been brought to a place of sufficient safety that Strahd cannot reach her without expending significant effort or drawing attention. In most paths through the campaign this means Vallaki, where the church of St. Andral provides genuine sanctuary while its bones remain in place. In other paths, it might mean Krezk and the pool at the Abbey of Saint Markovia.

"Beyond Strahd's immediate reach" does not mean permanently safe. Strahd is patient. He has waited centuries. But while this condition holds, Ireena is not the immediate tactical target she was in Barovia village, and the party can pursue the artifacts without the constant pressure of a direct threat to her.

## How It Is Reached

The party must physically escort Ireena from Barovia village and bring her to a location with genuine supernatural protection — a consecrated space, a place of holy power, or somewhere that meaningfully limits Strahd's access. The journey is dangerous. The roads are watched. Strahd may intervene directly or send servants to delay the party or intercept Ireena.

`scene.departure-to-vallaki` is the departure scene: the party leaves Barovia village with Ireena, having taken responsibility for her safety. The condition becomes true when that scene resolves with Ireena alive and the party outside the village walls heading toward sanctuary.

## How It Is Broken

This condition is broken if Ireena is captured, killed, or if the sanctuary she has reached is compromised. The theft of St. Andral's bones (`condition.bones-stolen`) would break this condition's effectiveness at Vallaki even if Ireena is physically present there. If Strahd reaches Ireena at any sanctuary and completes the transformation he has been pursuing across multiple of her lifetimes, this condition is irreversibly broken — and the broader campaign stakes change in a fundamental way.

## Connections

```json
{
  "satisfied_by": ["scene.departure-to-vallaki"],
  "violated_by": [],
  "required_by": []
}
```
