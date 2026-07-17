```json
{
  "id": "scene.completeness-req-conflict-flagged",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "primary_character": "character.product-manager",
  "location": "location.requirements-backlog",
  "object": "object.requirements-registry",
  "scene_type": ["resolution", "adversarial"],
  "owned_by": "product-team",
  "tags": ["requirements-conflict", "product-governance"],
  "pass_threshold": 0.75,
  "prominence": "major",
  "preconditions": [
    { "source": "scene.performance-req-approved", "outcome": "requirement-approved" }
  ],
  "world_change": [
    {
      "id": "conflict-flagged",
      "description": "The registry has detected a contradiction between the completeness requirement and the approved 500ms latency NFR; the completeness requirement is held in conflict-flagged status pending human resolution",
      "outcome_type": "state-change"
    }
  ],
  "expected_outcomes": [
    {
      "id": "scene.completeness-req-conflict-flagged/o1",
      "outcome": "outcome: The conflict checker detects the contradiction between the completeness requirement and the approved 500ms NFR severity: blocking"
    },
    {
      "id": "scene.completeness-req-conflict-flagged/o2",
      "outcome": "outcome: The completeness requirement is held in conflict-flagged status and does not enter the approved set severity: blocking"
    },
    {
      "id": "scene.completeness-req-conflict-flagged/o3",
      "outcome": "outcome: The conflict report identifies both conflicting requirement IDs and the specific world-state assertions that overlap severity: blocking"
    },
    {
      "id": "scene.completeness-req-conflict-flagged/o4",
      "outcome": "outcome: The PM is presented with explicit resolution paths rather than a generic error severity: warning"
    }
  ],
  "connections": {
    "follows_from": ["scene.performance-req-approved"],
    "leads_to": [],
    "contradicts": ["scene.performance-req-approved"],
    "rules_in_effect": ["rule.requirement-non-contradiction"]
  }
}
```

# Scene: Completeness Requirement Conflict Flagged

## Setup

You are the product manager. The performance NFR is approved. You return to the registry to author the second requirement from your stakeholder conversation: "the system must consider all historical user activity when generating recommendations." This is a functional requirement — it captures what users told you they want. You believe both requirements can coexist and that engineering will find a way to satisfy both. You save the draft and submit it for peer review. The reviewers approve it. You confirm the approval.

## The Interaction

You confirm the approval of the completeness requirement. The registry begins the conflict check against the updated approved set. The check takes slightly longer than usual — the assertion overlap detector is running a broader scan. The conflict checker icon turns amber. After three seconds, it turns red. A conflict report appears: requirement RC-007 ("response latency ≤ 500ms at p95") and the new completeness requirement assert world states that are mutually exclusive given current system performance characteristics. The completeness requirement moves to `conflict-flagged` status. It does not enter the approved set. The registry displays both requirement IDs side by side with the specific world-state assertion that triggered the flag. The PM is presented with three resolution paths: withdraw the completeness requirement, revise it to scope the completeness claim, or escalate to a stakeholder decision.

## Expected Outcomes

- outcome: The conflict checker detects the contradiction between the completeness requirement and the approved 500ms NFR
  severity: blocking
- outcome: The completeness requirement is held in conflict-flagged status and does not enter the approved set
  severity: blocking
- outcome: The conflict report identifies both conflicting requirement IDs and the specific world-state assertions that overlap
  severity: blocking
- outcome: The PM is presented with explicit resolution paths rather than a generic error
  severity: warning

## When It Goes Wrong

**Conflict checker false negative.** The conflict checker runs but fails to detect the overlap — both requirements are approved simultaneously. The contradiction surfaces later when engineering receives an impossible brief. This is the failure mode this rule exists to prevent. If this occurs, the two requirements must be manually reviewed and one placed back into conflict-flagged status, and the checker's assertion overlap detector must be recalibrated.

**PM dismisses without recording resolution.** The PM sees the conflict flag and closes the report without selecting a resolution path. The completeness requirement remains in conflict-flagged status indefinitely. The approved set is frozen — no new design reviews can proceed until the conflict is resolved.

## World Change

The approved requirements set now contains an unresolved contradiction signal. The completeness requirement is quarantined in conflict-flagged status. No design review can proceed against a requirements set with an unresolved conflict. The PM must resolve this contradiction — by revising, withdrawing, or escalating — before the design validation story can begin.

## Connections

- Follows from: `{{connections.follows_from.0}}`
- Contradicts: `{{connections.contradicts.0}}` — the two requirements assert mutually exclusive world states; in the `contract` genre this fires a validator warning pending human resolution
- Rules in effect: `{{connections.rules_in_effect.0}}`
