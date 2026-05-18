```json
{
  "id": "object.design-proposal",
  "type": "object",
  "version": "1.0",
  "status": "active",
  "owned_by": "product-team",
  "tags": ["requirements-conflict", "product-governance"],
  "outcomes": {
    "design-submitted": "A design proposal has been received and is queued for requirements compliance review",
    "design-approved": "The design satisfies all approved requirements including NFRs; engineering may proceed to implementation",
    "breach-detected": "The design violates at least one approved requirement; the violated requirement ID and the specific design decision causing the violation are identified in the breach report"
  },
  "exposes": ["design-approved", "breach-detected"],
  "depends_on": ["object.requirements-registry"],
  "connections": {
    "scenes": [
      "scene.design-proposal-submitted",
      "scene.design-accepted",
      "scene.freshness-breach-detected"
    ],
    "rules": ["rule.nfr-precedence"],
    "depends_on": ["object.requirements-registry"]
  }
}
```

# Object: Design Proposal

## What This Does

Receives a proposed design from engineering and evaluates it against the locked approved requirements set. Runs an automated NFR compliance check first — comparing each design decision against every active NFR before functional requirements are evaluated. If all NFRs are satisfied and functional requirements are met, the design is approved and engineering may proceed. If any NFR is violated, the design is rejected with a breach report naming the specific requirement and the specific design decision that caused the violation.

## What It Does Not Do

It does not suggest alternative designs. It does not negotiate NFR thresholds. It does not evaluate designs in isolation — a non-empty, internally consistent approved requirements set must exist before any design can be reviewed. It does not approve a design when the approved requirements set contains an unresolved contradiction.

## What It Depends On

`object.requirements-registry` — a non-empty, internally consistent approved requirements set must exist. The review cannot run against a requirements set containing a `conflict-flagged` requirement, as the baseline contract is undefined.

## Connections

- Scenes: `scene.design-proposal-submitted`, `scene.design-accepted`, `scene.freshness-breach-detected`
- Rule: `rule.nfr-precedence`
- Depends on: `object.requirements-registry`
