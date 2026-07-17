```json
{
  "id": "scene.design-accepted",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "primary_character": "character.product-manager",
  "location": "location.design-review-board",
  "object": "object.design-proposal",
  "scene_type": ["resolution", "happy-path"],
  "owned_by": "product-team",
  "tags": ["requirements-conflict", "product-governance", "happy-path"],
  "pass_threshold": 0.9,
  "prominence": "major",
  "preconditions": [
    { "source": "scene.design-proposal-submitted", "outcome": "design-submitted" }
  ],
  "world_change": [
    {
      "id": "design-approved",
      "description": "The design satisfies all approved requirements including NFRs; engineering has a cleared proposal and may proceed to implementation",
      "outcome_type": "verification"
    }
  ],
  "expected_outcomes": [
    {
      "id": "scene.design-accepted/o1",
      "outcome": "outcome: The compliance summary shows a green result for every approved requirement severity: blocking"
    },
    {
      "id": "scene.design-accepted/o2",
      "outcome": "outcome: The verdict field explicitly states \"Approved\" and lists the requirements version the design was evaluated against severity: blocking"
    },
    {
      "id": "scene.design-accepted/o3",
      "outcome": "outcome: Engineering receives an automated notification that implementation may proceed severity: blocking"
    },
    {
      "id": "scene.design-accepted/o4",
      "outcome": "outcome: The approval record is stored with the review ID, PM identity, timestamp, and requirements version \u2014 not just a boolean flag severity: warning"
    }
  ],
  "connections": {
    "follows_from": ["scene.design-proposal-submitted"],
    "leads_to": [],
    "contrasts_with": ["scene.freshness-breach-detected"],
    "rules_in_effect": ["rule.nfr-precedence", "rule.requirement-non-contradiction"]
  }
}
```

# Scene: Design Accepted

## Setup

You are the product manager. The NFR checker has completed its run. You are at the design review board. The progress indicator has turned green across all checks. The board is showing a full compliance summary — each approved requirement on the left, each relevant design decision on the right, and a green check on every row. You are about to read the full summary before confirming.

## The Interaction

You read through the compliance summary. The latency NFR: 45ms projected p95, threshold 500ms, green. The completeness NFR: rolling 90-day activity window confirmed in the design, threshold met, green. Privacy rule: all historical data processed in-environment, no external transfer, green. You scroll to the bottom. No violations. The verdict field reads "Approved — all requirements satisfied." You confirm the approval. The board generates an approval record with the review ID, timestamp, your name, and a reference to the approved requirements version used. Engineering receives an automated notification that the design has been cleared and implementation may begin.

## Expected Outcomes

- outcome: The compliance summary shows a green result for every approved requirement
  severity: blocking
- outcome: The verdict field explicitly states "Approved" and lists the requirements version the design was evaluated against
  severity: blocking
- outcome: Engineering receives an automated notification that implementation may proceed
  severity: blocking
- outcome: The approval record is stored with the review ID, PM identity, timestamp, and requirements version — not just a boolean flag
  severity: warning

## When It Goes Wrong

**PM confirms approval without reading all rows.** The PM scrolls to the verdict without reading the per-requirement rows. One row has a warning — not a violation, but a note that a design decision is at the edge of the NFR threshold. The PM misses it. The design proceeds to implementation. A requirement exists that the PM must acknowledge all rows, including warnings, before confirming approval.

**Approval record corrupted.** The board generates the approval but the record write fails. Engineering receives a notification but there is no stored approval record. The PM is shown an error. Engineering must be paused until the record is recreated. The design is not re-reviewed — only the record needs to be stored.

## World Change

The design is approved. Engineering may proceed to implementation. The approved requirements set remains locked as the implementation baseline — changes to requirements after this point require a new design review cycle.

## Connections

- Follows from: `{{connections.follows_from.0}}`
- Contrasts with: `{{connections.contrasts_with.0}}` — same design under review, different NFR compliance outcome
- Rules in effect: `{{connections.rules_in_effect.0}}`, `{{connections.rules_in_effect.1}}`
