```json
{
  "id": "scene.severity-assessment",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "primary_character": "character.support-engineer",
  "location": "location.investigation-workspace",
  "object": "object.issue-classifier",
  "scene_type": ["standard", "adversarial"],
  "prominence": "major",
  "pass_threshold": 0.9,
  "owned_by": "issue-triage",
  "tags": ["issue-triage"],
  "preconditions": [
    { "source": "scene.issue-intake", "outcome": "issue-claimed" }
  ],
  "world_change": [
    {
      "id": "severity-assigned",
      "description": "a severity label has been applied to the issue and the reporter has been notified of expected handling time",
      "outcome_type": "state-change"
    },
    {
      "id": "critical-flagged",
      "description": "issue has been classified critical, an escalation notification has been sent, and a senior engineer has been paged",
      "outcome_type": "state-change"
    },
    {
      "id": "standard-priority-set",
      "description": "issue has been assigned standard priority and queued for investigation in the current sprint",
      "outcome_type": "state-change"
    }
  ],
  "character_state": {
    "emotional": "inquisitive",
    "expectation": "the reported failure maps clearly to one severity tier",
    "fear": "the criteria are ambiguous and I assign the wrong tier, setting a wrong expectation with the reporter"
  },
  "character_state_after": {
    "emotional": "confident",
    "shift": "severity is set, the reporter has a response time commitment, and the path forward is unambiguous"
  },
  "expected_outcomes": [
    {
      "id": "scene.severity-assessment/o1",
      "outcome": "outcome: A severity label is applied to the issue before any investigation work begins severity: blocking"
    },
    {
      "id": "scene.severity-assessment/o2",
      "outcome": "outcome: The severity tier matches the criteria in the rubric \u2014 the engineer can cite which criterion was applied severity: blocking"
    },
    {
      "id": "scene.severity-assessment/o3",
      "outcome": "outcome: The reporter receives a notification confirming severity and expected response window severity: blocking"
    },
    {
      "id": "scene.severity-assessment/o4",
      "outcome": "outcome: If the issue is Critical, a senior engineer is paged within fifteen minutes of classification severity: blocking"
    },
    {
      "id": "scene.severity-assessment/o5",
      "outcome": "outcome: The engineer can articulate why the adjacent tier was not chosen severity: warning"
    }
  ],
  "connections": {
    "follows_from": ["scene.issue-intake"],
    "leads_to": ["scene.reproduction-attempt"],
    "rules_in_effect": ["rule.severity-classification"]
  }
}
```

# Scene: Severity Assessment

## Setup

You have claimed the issue and read the report. You open the severity classification rubric. It has four tiers: **Critical** (data loss or security breach, service down for multiple accounts), **High** (core feature broken for a segment of users, no workaround), **Medium** (feature broken, workaround exists), **Low** (cosmetic or edge-case). The reported failure — a save action that silently discards data — is a core feature on a named surface. The reporter says it happens every time. You need to assign a tier before investigation can begin.

## The Interaction

You read the rubric criteria for Critical and High. Critical requires a service-level impact — this is one account, one surface. High requires the core feature to be broken with no workaround. You check whether a workaround exists: can the user save their profile any other way? The product does not expose a secondary save path on the edit profile page. You mark the issue **High**. You are not certain this is not Critical — the silent data loss language is concerning — but the single-account scope keeps it below Critical's threshold. You set the severity to High in the tracker, which sets the SLA clock: first response within four hours, investigation complete within two business days. The tracker sends an automated notification to the reporter confirming the severity and the response window.

## Expected Outcomes

- outcome: A severity label is applied to the issue before any investigation work begins
  severity: blocking
- outcome: The severity tier matches the criteria in the rubric — the engineer can cite which criterion was applied
  severity: blocking
- outcome: The reporter receives a notification confirming severity and expected response window
  severity: blocking
- outcome: If the issue is Critical, a senior engineer is paged within fifteen minutes of classification
  severity: blocking
- outcome: The engineer can articulate why the adjacent tier was not chosen
  severity: warning

## When It Goes Wrong

**Ambiguous report makes tier determination impossible.** The description does not contain enough information to determine scope (one account or many?) or frequency (consistent or intermittent?). The engineer cannot satisfy the rubric without more data. The correct action is to set the status to **Needs Info**, post a targeted question to the reporter, and defer severity assignment until answered. Investigation does not begin on an unlabelled issue.

**Engineer assigns Critical when High is correct.** The SLA clock starts at Critical's stricter threshold. A senior engineer is paged unnecessarily. The correction procedure requires a severity-change note explaining the reclassification — the audit trail must show what information changed the assessment, not just that the tier was updated.

**Severity criteria conflict.** Two criteria produce different tiers for the same report (e.g., single-account data loss scores Critical by impact type but Medium by scope). The correct action is to escalate to a second engineer for a second read before setting. The issue status becomes **Under Classification Review** until resolved.

## World Change

The issue now has a severity label. The reporter has a response time commitment. The engineer has a classification justification on record. If the issue is Critical, a senior engineer is already involved. Investigation may now begin — `rule.severity-classification` is satisfied.

## Connections

- Follows from: `{{connections.follows_from.0}}`
- Leads to: `{{connections.leads_to.0}}`
- Rules in effect: `{{connections.rules_in_effect.0}}`
