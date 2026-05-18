```json
{
  "id": "location.design-review-board",
  "type": "location",
  "version": "1.0",
  "status": "active",
  "owned_by": "product-team",
  "tags": ["requirements-conflict", "product-governance"],
  "system_state": "{ approved_requirements: locked, design_under_review: true, nfr_check: active }",
  "connections": {
    "reached_from": ["location.requirements-backlog"],
    "leads_to": [],
    "characters_who_visit": ["character.product-manager"],
    "objects_present": ["object.design-proposal"],
    "rules_in_effect": ["rule.nfr-precedence", "rule.requirement-non-contradiction"]
  }
}
```

# Location: The Design Review Board

## What This Place Is

The formal review context where a proposed design is evaluated against the locked, approved requirements set. Requirements cannot be changed here — they are the contract. The design must satisfy them, or the design is rejected. The NFR checker runs automatically as part of every review, checking each design decision against every active NFR before the functional requirements are evaluated.

## The Atmosphere

Deliberate. The approved requirements are displayed in a read-only panel on one side; the design proposal on the other. There is a clear before/after structure to the interaction: the PM arrives with a design and leaves with a verdict. The NFR checker produces a report rather than an opinion — pass or fail, with specific violations identified by requirement ID and the design decision that caused them.

## What Is Present Here

The locked approved requirements set. The design proposal document. An automated NFR compliance checker. A verdict field: approved or rejected. If rejected, a breach report naming the violated requirement, the specific design decision that caused the violation, and the delta between the NFR threshold and the design's projected behaviour.

## How You Arrive

From the requirements backlog, after at least one requirement has been approved. The PM arrives here when engineering has submitted a design for requirements compliance review. The approved requirements set must be non-empty and internally consistent — a set containing an unresolved contradiction cannot be used as a review baseline.

## How You Leave

With an approved design (all approved requirements including NFRs are satisfied; engineering may proceed) or with a breach report (at least one approved NFR has been violated; the design must be revised before re-submission).

## Connections

- Reached from: `location.requirements-backlog`
- Objects present: `object.design-proposal`
- Rules in effect: `rule.nfr-precedence`, `rule.requirement-non-contradiction`
