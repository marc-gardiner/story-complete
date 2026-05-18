```json
{
  "id": "location.requirements-backlog",
  "type": "location",
  "version": "1.0",
  "status": "active",
  "owned_by": "product-team",
  "tags": ["requirements-conflict", "product-governance"],
  "system_state": "{ requirements_session: open, approved_set: readable, conflict_check: enabled }",
  "connections": {
    "reached_from": [],
    "leads_to": ["location.design-review-board"],
    "characters_who_visit": ["character.product-manager"],
    "objects_present": ["object.requirements-registry"],
    "rules_in_effect": ["rule.requirement-non-contradiction"]
  }
}
```

# Location: The Requirements Backlog

## What This Place Is

The live requirements registry — an open authoring session where requirements are drafted, versioned, and submitted for peer review. This is not a finished document; it is a workspace under active change. Approved requirements are visible in a locked sidebar column alongside drafts under review. The conflict checker runs on every save and every approval action.

## The Atmosphere

Focused, slightly pressured. The PM is in writing mode. There are open entries, inline comments from reviewers, and the full approved set visible for reference. The interface is functional, not ceremonial — this is a working document, not a presentation. The conflict checker status sits in the corner: grey when idle, amber when a potential conflict is being evaluated, red when a contradiction has been flagged.

## What Is Present Here

The full approved requirements set for this feature. Draft requirements under active authoring. A conflict-check status indicator. Version history per requirement. A submit-for-review action that triggers peer review before any requirement can enter the approved set.

## How You Arrive

From a feature brief, a stakeholder conversation, or a prior approved story. The PM arrives here with a requirement in mind — something observed in research, heard from a stakeholder, or derived from an adjacent spec. They arrive with intent to author, not to browse.

## How You Leave

With a newly approved requirement (the requirement passed peer review and joined the approved set) or with a conflict flag (the registry detected a contradiction between the submitted requirement and an existing approved one). You do not leave this location without a clear outcome.

## Connections

- Leads to: `location.design-review-board`
- Objects present: `object.requirements-registry`
- Rules in effect: `rule.requirement-non-contradiction`
