```json
{
  "id": "scene.freshness-breach-detected",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "primary_character": "character.product-manager",
  "location": "location.design-review-board",
  "object": "object.design-proposal",
  "scene_type": ["resolution", "adversarial"],
  "owned_by": "product-team",
  "tags": ["requirements-conflict", "product-governance"],
  "pass_threshold": 0.75,
  "prominence": "major",
  "preconditions": [
    { "source": "scene.design-proposal-submitted", "outcome": "design-submitted" }
  ],
  "world_change": [
    {
      "id": "breach-detected",
      "description": "The design violates the completeness NFR: the 24-hour cache rebuild cycle excludes user activity from the preceding 24-hour window; the design is rejected and must be revised",
      "outcome_type": "state-change"
    }
  ],
  "expected_outcomes": [
    {
      "id": "scene.freshness-breach-detected/o1",
      "outcome": "outcome: The NFR checker identifies the completeness violation with the specific violated requirement ID and the specific design decision that caused it severity: blocking"
    },
    {
      "id": "scene.freshness-breach-detected/o2",
      "outcome": "outcome: The verdict field reads \"Rejected\" and the breach report is generated before any PM confirmation step severity: blocking"
    },
    {
      "id": "scene.freshness-breach-detected/o3",
      "outcome": "outcome: Engineering receives an automated notification that the design has been rejected with the breach report attached severity: blocking"
    },
    {
      "id": "scene.freshness-breach-detected/o4",
      "outcome": "outcome: The breach report includes the delta between the NFR threshold and the design's actual behaviour \u2014 not just a pass/fail flag severity: warning"
    }
  ],
  "connections": {
    "follows_from": ["scene.design-proposal-submitted"],
    "leads_to": [],
    "contradicts": ["scene.design-accepted"],
    "contrasts_with": ["scene.design-accepted"],
    "rules_in_effect": ["rule.nfr-precedence", "rule.requirement-non-contradiction"]
  }
}
```

# Scene: Freshness Breach Detected

## Setup

You are the product manager. The NFR checker has completed its run. The latency NFR passed. But the progress indicator paused on the completeness row. The amber icon appeared. The checker is still working. You wait. After a moment, the row turns red.

## The Interaction

The NFR checker has flagged a violation. The compliance summary shows one red row: the completeness requirement. The violation detail reads: "cache rebuild cycle (24 hours) excludes user activity from the preceding 24-hour window. Requirement assertion: the system must consider at least 90 days of user activity per query. Actual: approximately 89 days when the cache was rebuilt this morning; 88.9 days if a query runs one hour before the next rebuild. Delta: the cache excludes recent activity, which is the activity most predictive of current user intent." The NFR checker has applied `rule.nfr-precedence`: the completeness NFR takes precedence over the design decision to use a 24-hour cache, regardless of how well the design satisfies the latency NFR. The verdict field reads "Rejected — breach of completeness requirement." The board generates a breach report with the violated requirement ID, the design decision that caused the violation, and the projected delta. Engineering receives an automated notification that the design has been rejected and must be revised before re-submission.

## Expected Outcomes

- outcome: The NFR checker identifies the completeness violation with the specific violated requirement ID and the specific design decision that caused it
  severity: blocking
- outcome: The verdict field reads "Rejected" and the breach report is generated before any PM confirmation step
  severity: blocking
- outcome: Engineering receives an automated notification that the design has been rejected with the breach report attached
  severity: blocking
- outcome: The breach report includes the delta between the NFR threshold and the design's actual behaviour — not just a pass/fail flag
  severity: warning

## When It Goes Wrong

**NFR checker misses the staleness dimension.** The checker validates that the cache covers a 90-day range but does not check whether the window's leading edge includes recent activity. The design passes the NFR check incorrectly. The violation surfaces later in production when users report that very recent activity is not reflected in recommendations. The checker's staleness detection must be added as a distinct sub-check.

**PM overrides the breach verdict.** The PM records a manual override — accepting the design despite the breach, documented as a trade-off. If exercised without stakeholder approval, the override is flagged as "unapproved trade-off." The design proceeds but the record carries a permanent notation that an NFR was knowingly violated. This notation appears in all future design reviews for this feature.

## World Change

The design has been rejected. A breach report is on record identifying the violated requirement and the specific design decision that caused it. Engineering must revise the design — either by changing the cache rebuild strategy to include more recent activity, or by escalating the completeness requirement for revision — before a new design may be submitted. The approved requirements set remains locked.

## Connections

- Follows from: `{{connections.follows_from.0}}`
- Contradicts: `{{connections.contradicts.0}}` — the two scenes give contradictory verdicts on the same design; in the `contract` genre this fires a validator warning pending human resolution
- Contrasts with: `{{connections.contrasts_with.0}}` — same design, same reviewer, different NFR compliance outcome
- Rules in effect: `{{connections.rules_in_effect.0}}`, `{{connections.rules_in_effect.1}}`
