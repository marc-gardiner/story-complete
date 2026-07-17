```json
{
  "id": "scene.performance-req-approved",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "primary_character": "character.product-manager",
  "location": "location.requirements-backlog",
  "object": "object.requirements-registry",
  "scene_type": ["standard", "happy-path"],
  "owned_by": "product-team",
  "tags": ["requirements-conflict", "product-governance", "happy-path"],
  "pass_threshold": 0.9,
  "prominence": "major",
  "preconditions": [
    { "source": "scene.requirement-drafting", "outcome": "drafting-session-opened" }
  ],
  "world_change": [
    {
      "id": "requirement-approved",
      "description": "The 500ms response latency NFR has passed peer review and is now in the approved requirements set; it is an active contract for all downstream design proposals",
      "outcome_type": "state-change"
    }
  ],
  "expected_outcomes": [
    {
      "id": "scene.performance-req-approved/o1",
      "outcome": "outcome: The requirement moves from pending review to the approved set on PM confirmation severity: blocking"
    },
    {
      "id": "scene.performance-req-approved/o2",
      "outcome": "outcome: The conflict checker runs on the updated approved set immediately after approval and reports clean severity: blocking"
    },
    {
      "id": "scene.performance-req-approved/o3",
      "outcome": "outcome: The approved requirement is visible as a reference target for future design proposals and for the conflict checker when new requirements are submitted severity: blocking"
    },
    {
      "id": "scene.performance-req-approved/o4",
      "outcome": "outcome: The registry records the approvers, timestamps, and the PM's clarifying edit as part of the requirement's history severity: warning"
    }
  ],
  "connections": {
    "follows_from": ["scene.requirement-drafting"],
    "leads_to": ["scene.completeness-req-conflict-flagged", "scene.design-proposal-submitted"],
    "rules_in_effect": ["rule.requirement-non-contradiction"]
  }
}
```

# Scene: Performance Requirement Approved

## Setup

You are the product manager. Your drafted performance requirement — "the system must respond to any recommendation query within 500ms at p95" — has completed peer review. Two reviewers have signed off: a senior engineer and a principal developer. You receive the review result in the registry. Both approvals are recorded. There is one inline note from the principal developer: "this will constrain the model's context window — worth being explicit in the description." The requirement is waiting for your confirmation to move it to the approved set.

## The Interaction

You read both approvals and the principal's note. You add a clarifying sentence to the description: "this threshold constrains the context window available to the recommendation model — implementations must operate within this window." You confirm the approval. The registry moves the requirement from pending review to the approved set. The conflict checker runs immediately on the updated approved set and reports clean — no existing approved requirement asserts a world state incompatible with the 500ms ceiling. The requirement now appears in the locked column of the approved requirements sidebar with a green approved badge and a timestamp.

## Expected Outcomes

- outcome: The requirement moves from pending review to the approved set on PM confirmation
  severity: blocking
- outcome: The conflict checker runs on the updated approved set immediately after approval and reports clean
  severity: blocking
- outcome: The approved requirement is visible as a reference target for future design proposals and for the conflict checker when new requirements are submitted
  severity: blocking
- outcome: The registry records the approvers, timestamps, and the PM's clarifying edit as part of the requirement's history
  severity: warning

## When It Goes Wrong

**Reviewer approves with a blocking comment outstanding.** A reviewer marks the requirement as approved but has an open comment flagged as "blocking." The registry rejects the confirmation action and displays the blocking comment prominently. The PM must resolve the comment — by updating the requirement or by getting the reviewer to downgrade the flag — before the approval can complete.

**Post-approval conflict check fails.** The registry accepts the approval but the conflict checker run on the updated set times out. The requirement is moved to approved but tagged "conflict check pending." The PM is warned that the requirement is in the approved set but has not yet been validated against all existing requirements. Any design review is gated until the pending check completes.

## World Change

The 500ms response latency NFR is now in the approved requirements set. All downstream design proposals must satisfy it. Any future requirement whose world-state assertions are incompatible with a 500ms response ceiling will trigger the conflict checker when submitted.

## Connections

- Follows from: `{{connections.follows_from.0}}`
- Leads to: `{{connections.leads_to.0}}`, `{{connections.leads_to.1}}`
- Rules in effect: `{{connections.rules_in_effect.0}}`
