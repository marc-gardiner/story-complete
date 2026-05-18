```json
{
  "id": "object.requirements-registry",
  "type": "object",
  "version": "1.0",
  "status": "active",
  "owned_by": "product-team",
  "tags": ["requirements-conflict", "product-governance"],
  "outcomes": {
    "drafting-session-opened": "A new requirements authoring session is open; the PM has a blank requirement ready to fill in",
    "requirement-approved": "The requirement passed peer review and has been added to the approved set; it may now be referenced by design proposals",
    "conflict-flagged": "The registry detected a contradiction between the submitted requirement and an existing approved requirement; the new requirement is held pending human resolution"
  },
  "exposes": ["requirement-approved", "conflict-flagged"],
  "connections": {
    "scenes": [
      "scene.requirement-drafting",
      "scene.performance-req-approved",
      "scene.completeness-req-conflict-flagged"
    ],
    "rules": ["rule.requirement-non-contradiction"],
    "depends_on": []
  }
}
```

# Object: Requirements Registry

## What This Does

Manages the lifecycle of product requirements from draft to approval. A requirement enters as a draft, moves through peer review, and either joins the approved set or is held as conflict-flagged. The registry maintains the approved set as an internally consistent collection — no two approved requirements may assert mutually exclusive world states. When a new requirement is submitted that would violate this constraint, the registry surfaces a conflict flag rather than silently approving the requirement.

## What It Does Not Do

It does not resolve conflicts. It does not tell the PM which conflicting requirement is correct. It does not evaluate designs against requirements — that is `object.design-proposal`'s responsibility. It does not auto-approve requirements or bypass peer review. It does not allow a requirement in `conflict-flagged` status to participate in a design review.

## What It Depends On

Nothing upstream. The registry is the entry point for requirements governance in this universe.

## Connections

- Scenes: `scene.requirement-drafting`, `scene.performance-req-approved`, `scene.completeness-req-conflict-flagged`
- Rule: `rule.requirement-non-contradiction`
