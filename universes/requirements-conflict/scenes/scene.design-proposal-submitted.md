```json
{
  "id": "scene.design-proposal-submitted",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "primary_character": "character.product-manager",
  "location": "location.design-review-board",
  "object": "object.design-proposal",
  "scene_type": "threshold",
  "owned_by": "product-team",
  "tags": ["requirements-conflict", "product-governance"],
  "pass_threshold": 0.9,
  "prominence": "moderate",
  "world_change": [
    {
      "id": "design-submitted",
      "description": "A design proposal has been received and queued for requirements compliance review; the NFR checker is running",
      "outcome_type": "state-change"
    }
  ],
  "expected_outcomes": [
    {
      "id": "scene.design-proposal-submitted/o1",
      "outcome": "outcome: The design proposal is accepted and queued for review severity: blocking"
    },
    {
      "id": "scene.design-proposal-submitted/o2",
      "outcome": "outcome: The NFR checker begins running automatically on submission and the PM can observe its progress severity: blocking"
    },
    {
      "id": "scene.design-proposal-submitted/o3",
      "outcome": "outcome: The latency NFR check passes \u2014 the design's projected p95 response time is within the 500ms threshold severity: blocking"
    },
    {
      "id": "scene.design-proposal-submitted/o4",
      "outcome": "outcome: The review board clearly cross-references each design decision to the requirements it is evaluated against severity: warning"
    }
  ],
  "connections": {
    "follows_from": ["scene.performance-req-approved"],
    "leads_to": ["scene.design-accepted", "scene.freshness-breach-detected"],
    "rules_in_effect": ["rule.nfr-precedence", "rule.requirement-non-contradiction"]
  }
}
```

# Scene: Design Proposal Submitted

## Setup

You are the product manager. The requirements conflict has been resolved: the completeness requirement has been scoped down to "the system must consider at least 90 days of user activity" — a constraint that engineering has confirmed is achievable within the 500ms NFR. Both requirements are now in the approved set. Engineering has submitted a design: a pre-computed recommendation cache, rebuilt every 24 hours using a rolling 90-day activity window, served from memory on each query. Projected p95 response time: 45ms. You open the design review board and submit the proposal for compliance review.

## The Interaction

You upload the design document to the review board. The system confirms receipt and assigns it a review ID. The NFR checker begins running automatically — it reads the approved requirements set and begins checking each design decision against the active NFRs. The first check is the latency NFR: the design projects 45ms p95 response time against the 500ms threshold. The checker marks it green. You watch the progress indicator while the remaining NFR checks run. The design review board shows the approved requirements set in a locked read-only panel on the left and the design decisions on the right, with each decision cross-referenced to the relevant requirement.

## Expected Outcomes

- outcome: The design proposal is accepted and queued for review
  severity: blocking
- outcome: The NFR checker begins running automatically on submission and the PM can observe its progress
  severity: blocking
- outcome: The latency NFR check passes — the design's projected p95 response time is within the 500ms threshold
  severity: blocking
- outcome: The review board clearly cross-references each design decision to the requirements it is evaluated against
  severity: warning

## When It Goes Wrong

**Design submitted against an inconsistent requirements set.** Engineering submits the design before the PM has resolved the completeness requirement conflict. The review board rejects the submission with a specific error: "requirements set contains an unresolved conflict — design review cannot proceed until the conflict is resolved." The PM must return to the registry and resolve the conflict before re-submitting.

**Design document incomplete.** The uploaded design document does not include projected performance metrics for the NFR checker. The review board accepts the submission but flags the review as "incomplete — performance projections required." The PM must obtain the missing metrics from engineering before the NFR check can complete.

## World Change

The design proposal is under active review. The requirements set is locked for the duration of the review — no new requirements can be submitted until the review concludes. The NFR checker is running.

## Connections

- Follows from: `{{connections.follows_from.0}}` (cross-story predecessor; world state supplied by `story.requirements-conflict-detection`)
- Leads to: `{{connections.leads_to.0}}`, `{{connections.leads_to.1}}`
- Rules in effect: `{{connections.rules_in_effect.0}}`, `{{connections.rules_in_effect.1}}`
