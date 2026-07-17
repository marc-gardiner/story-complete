```json
{
  "id": "scene.requirement-drafting",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "primary_character": "character.product-manager",
  "location": "location.requirements-backlog",
  "object": "object.requirements-registry",
  "scene_type": "threshold",
  "owned_by": "product-team",
  "tags": ["requirements-conflict", "product-governance"],
  "pass_threshold": 0.9,
  "prominence": "moderate",
  "world_change": [
    {
      "id": "drafting-session-opened",
      "description": "A new requirements authoring session is open in the registry; the PM has begun drafting a new requirement",
      "outcome_type": "state-change"
    }
  ],
  "expected_outcomes": [
    {
      "id": "scene.requirement-drafting/o1",
      "outcome": "outcome: The PM can successfully create a new requirement entry with all required fields populated severity: blocking"
    },
    {
      "id": "scene.requirement-drafting/o2",
      "outcome": "outcome: The registry marks the new requirement as pending peer review, not yet approved severity: blocking"
    },
    {
      "id": "scene.requirement-drafting/o3",
      "outcome": "outcome: The conflict checker runs automatically on save and reports clean for a requirement with no overlapping world-state assertions in the existing approved set severity: blocking"
    },
    {
      "id": "scene.requirement-drafting/o4",
      "outcome": "outcome: The PM understands that peer review is required before the requirement enters the approved set severity: warning"
    }
  ],
  "connections": {
    "follows_from": [],
    "leads_to": ["scene.performance-req-approved"],
    "rules_in_effect": ["rule.requirement-non-contradiction"]
  }
}
```

# Scene: Requirement Drafting

## Setup

You are the product manager. You have just finished a stakeholder conversation in which two competing user needs emerged clearly: users want fast recommendations, and users want recommendations that account for their full history. You open the requirements registry. The approved set for this feature is visible in the sidebar — six previously approved requirements for adjacent capabilities, all internally consistent. The conflict checker is idle. You have two requirements to write, and you plan to handle them one at a time.

## The Interaction

You create a new requirement entry. The registry prompts you for a title, a description, a category (functional or non-functional), and a world-state assertion — the specific claim about the system's state that this requirement makes. You fill in the performance requirement first: title "Response Latency NFR," category "non-functional," assertion "the system must respond to any recommendation query within 500ms at p95." You save the draft. The registry acknowledges the entry, assigns it a requirement ID, and marks it as pending peer review. The conflict checker scans the draft against the current approved set and reports clean.

## Expected Outcomes

- outcome: The PM can successfully create a new requirement entry with all required fields populated
  severity: blocking
- outcome: The registry marks the new requirement as pending peer review, not yet approved
  severity: blocking
- outcome: The conflict checker runs automatically on save and reports clean for a requirement with no overlapping world-state assertions in the existing approved set
  severity: blocking
- outcome: The PM understands that peer review is required before the requirement enters the approved set
  severity: warning

## When It Goes Wrong

**Required field missing.** The PM attempts to save a requirement without filling in the world-state assertion field. The registry rejects the save and highlights the missing field with a specific error message explaining why it is required. The incomplete entry remains open for the PM to complete — it is not discarded.

**Conflict checker unavailable.** The PM saves the draft but the conflict checker fails to respond within its timeout. The registry accepts the draft as pending review but flags it with a "conflict check pending" status rather than "clean." The PM is informed that the automated check will run when the checker recovers, and that peer review remains the backstop.

## World Change

Opening a drafting session does not change the approved requirements set. The PM has begun authoring but no requirement has entered the approved set. The world state changes only when a requirement is approved or flagged — not at the point of drafting.

## Connections

- Leads to: `{{connections.leads_to.0}}`
- Rules in effect: `{{connections.rules_in_effect.0}}`
