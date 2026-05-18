```json
{
  "id": "rule.nfr-precedence",
  "type": "rule",
  "version": "1.0",
  "status": "active",
  "category": "reliability",
  "assertion": "When a design decision satisfies a functional requirement but violates an active NFR, the design decision is rejected. NFRs are not negotiable at design review time.",
  "applies_to": ["object.design-proposal"],
  "review_frequency": "on-architecture-change",
  "owned_by": "product-team",
  "mitigation": "The design is returned to engineering with a breach report identifying the violated NFR, the specific design decision that caused the violation, and the delta between the NFR threshold and the design's projected behaviour. The PM documents the breach as a known trade-off requiring stakeholder approval, or the violating requirement must be revised before a new design can be submitted.",
  "actant_roles": {
    "story.requirements-conflict-detection": "Helper",
    "story.design-validation": "Opponent"
  }
}
```

# Rule: NFR Precedence

Non-functional requirements are constraints on the system's behaviour under all conditions — not preferences subject to trade-off at design time. When a design satisfies a functional requirement at the cost of violating an NFR, the design is not a partial success. It is a breach. The rule is enforced at design review, not retrospectively.

## Why This Matters

Functional requirements describe what the system does. NFRs describe the terms under which it does it. A system that retrieves recommendations but does so in 3 seconds has not met its requirements — it has met one and violated another. Treating NFR violations as acceptable trade-offs at design time produces a spec that cannot be trusted. `rule.nfr-precedence` makes the hierarchy explicit before engineering begins work.

## The Constraint

Applied at design review time by `object.design-proposal`. Every design decision is checked against active NFRs before functional requirements. If a decision violates an NFR, the review stops at that point — the design fails regardless of how well it satisfies functional requirements.

## Consequence

A design rejected under this rule produces a breach report. The report names the violated NFR, the design decision that caused the violation, and the projected behaviour delta. Engineering must revise the design before re-submission. The PM may alternatively escalate to a stakeholder decision to explicitly trade the NFR — but that decision must be recorded as a formal requirement change, not silently absorbed into the design.
