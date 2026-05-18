```json
{
  "id": "location.investigation-workspace",
  "type": "location",
  "version": "1.0",
  "status": "active",
  "owned_by": "issue-triage",
  "tags": ["issue-triage"],
  "system_state": { "issue_assigned": true, "severity_set": false },
  "connections": {
    "reached_from": ["location.issue-queue"],
    "leads_to": ["location.issue-closed"],
    "characters_who_visit": ["character.support-engineer"],
    "objects_present": ["object.issue-classifier", "object.reproduction-environment", "object.resolution-tracker"],
    "rules_in_effect": ["rule.severity-classification", "rule.reproduction-required"]
  }
}
```

# Location: Investigation Workspace

## What This Place Is

The active investigation context for a single claimed issue. The engineer is here from the moment they claim an issue through severity classification, reproduction attempt, and fix verification — until the issue is ready to close. The workspace holds one issue at a time.

This is where most of the triage process happens. Severity is set here. The reproduction environment is configured and run here. The fix is written and verified here. The issue does not move to closed until the work at this location is complete.

## The Atmosphere

Focused. The engineer has a specific problem in front of them. The issue report is open alongside the codebase, the reproduction environment, and the tracker. There are no unrelated interruptions — the workspace is scoped to this one issue. The ambient pressure here is different from the queue: a claimed issue has an SLA clock running. The engineer is responsible for what happens next.

The work here can feel like detective work when it goes well — evidence gathered, hypothesis tested, conclusion drawn. When it goes poorly (environment mismatch, flaky reproduction, ambiguous root cause), it can feel like operating in fog.

## What Is Present Here

The full text of the issue report. The issue tracker showing the current status, severity, and history. The reproduction environment: a staging instance at the production version. The codebase. The classification rubric. All three objects are available and in active use at different stages of the investigation.

## How You Arrive

You arrive from the issue queue when you claim an issue. You land here with the issue report open and the severity unset. `rule.severity-classification` governs entry to all investigation work — you cannot proceed beyond intake without applying a severity label.

## How You Leave

You leave when the issue is ready to close — when a fix has been verified against the reproduction steps, or when reproduction has conclusively failed and the cannot-reproduce documentation is complete. In both cases, you move to the issue-closed location to perform the closure.

You may leave temporarily to provision a different reproduction environment, consult a colleague, or wait for the reporter to respond. In all these cases you return here before closing.

## Connections

- Reached from: `{{connections.reached_from.0}}`
- Leads to: `{{connections.leads_to.0}}`
- Characters who visit: `{{connections.characters_who_visit.0}}`
- Objects present: `{{connections.objects_present.0}}`, `{{connections.objects_present.1}}`, `{{connections.objects_present.2}}`
- Rules in effect: `{{connections.rules_in_effect.0}}`, `{{connections.rules_in_effect.1}}`
