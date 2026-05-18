```json
{
  "id": "rule.requirement-non-contradiction",
  "type": "rule",
  "version": "1.0",
  "status": "active",
  "category": "physics",
  "assertion": "No two simultaneously active approved requirements may assert mutually exclusive world states. Any submission that would produce such a contradiction is held as conflict-flagged until a human resolution is recorded.",
  "applies_to": ["object.requirements-registry"],
  "review_frequency": "on-world-change",
  "owned_by": "product-team",
  "mitigation": "The conflicting requirement is quarantined in conflict-flagged status. The PM is notified with both requirement IDs and the specific world-state assertions that conflict. No resolution is automatic — a human decision is required before either requirement can advance to approved or be withdrawn.",
  "actant_roles": {
    "story.requirements-conflict-detection": "Helper",
    "story.design-validation": "Helper"
  }
}
```

# Rule: Requirement Non-Contradiction

This rule is the physics of the requirements world. An approved requirements set is not merely a list — it is a contract that asserts a consistent world state. Two requirements that assert opposite states cannot both be simultaneously true. The registry enforces this constraint at submission time, not at design time.

## Why This Matters

A PM who authors two conflicting requirements without knowing it creates downstream damage in both directions: engineering receives an impossible brief, and the PM loses credibility when the contradiction is discovered late. Surfacing conflicts at submission time — before any design work begins — is the cheapest possible point of intervention.

## The Constraint

The rule fires when a submitted requirement's world-state assertions overlap with an existing approved requirement's assertions in a mutually exclusive way. "Response time ≤ 500ms at p95" and "process all historical user data for each query" may appear compatible until system performance characteristics make one impossible given the other. The registry flags the potential conflict for human review rather than approving both silently.

## Consequence

A requirement that triggers this rule enters `conflict-flagged` status. It is not rejected outright — the PM may be correct, and the conflict may be resolvable through design. But it cannot enter the approved set until the contradiction is documented and a resolution path is declared by a human decision-maker.
