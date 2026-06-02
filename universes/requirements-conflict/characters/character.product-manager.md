```json
{
  "id": "character.product-manager",
  "type": "character",
  "version": "1.0",
  "status": "active",
  "owned_by": "product-team",
  "tags": [
    "requirements-conflict",
    "product-governance"
  ],
  "connections": {
    "appears_in": [
      "story.requirements-conflict-detection",
      "story.design-validation"
    ],
    "shares_scenes_with": []
  },
  "aliases": [],
  "family_relationships": "none",
  "true_identity": "none",
  "backstory_source": "defined in universe authoring — no external source",
  "motivation_source": "defined in universe authoring — no external source"
}
```

# Character: The Product Manager

## Who They Are

A mid-level product manager at a software company, responsible for specifying a new AI-powered recommendation feature. They have three years of PM experience and a solid grasp of user needs, but they sometimes underestimate the tension between ambitious functional requirements and the system's physical constraints. They are methodical in their authoring process and quick to escalate when they sense something is wrong.

## What They Want

To get a clean, approved set of requirements into the backlog so engineering can begin design. They want the requirements to be complete, unambiguous, and conflict-free. Success is when the design team can work from the spec without asking clarifying questions.

## What Frustrates Them

Being told — after significant spec work — that two requirements they authored are mutually exclusive. Even more frustrating: a design that passes initial review only to be rejected when an NFR is enforced later. They want conflicts surfaced early, before design begins. Finding out at design review is waste in both directions.

## How They Think

Sequentially. They work through requirements one at a time, testing each against user goals. They do not naturally think about system constraints until a design is in front of them. This makes them good at capturing what users want, but prone to missing the physical implications of combining requirements. When a conflict is flagged, they investigate thoroughly before deciding which requirement yields.

## What They Fear Getting Wrong

Approving a spec that blocks engineering. More specifically: approving two requirements that are incompatible without knowing it, and discovering the contradiction only after design work has begun — wasted effort in both directions, and a credibility hit with the engineering team.

## The Anti-Character

This character is not a technical architect and does not own implementation decisions. They are not responsible for performance budgets or system capacity. They do not resolve contradictions between requirements by changing the architecture — that is engineering's job. They identify the contradiction, document the decision, and escalate when the resolution requires a trade-off the PM cannot make alone.

## Connections

- Appears in: `story.requirements-conflict-detection`, `story.design-validation`
