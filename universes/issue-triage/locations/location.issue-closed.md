```json
{
  "id": "location.issue-closed",
  "type": "location",
  "version": "1.0",
  "status": "active",
  "owned_by": "issue-triage",
  "tags": ["issue-triage"],
  "system_state": { "issue_assigned": true, "issue_status": "closed" },
  "connections": {
    "reached_from": ["location.investigation-workspace"],
    "characters_who_visit": ["character.support-engineer"],
    "objects_present": ["object.resolution-tracker"],
    "rules_in_effect": ["rule.reproduction-required"]
  }
}
```

# Location: Issue Closed

## What This Place Is

The terminal state of any issue that has reached a final disposition. An issue arrives here when the resolution tracker closes it — either as Fixed or as Cannot Reproduce. This location has no exits. An issue in the closed state does not re-enter the investigation workspace unless a new occurrence is reported and the issue is explicitly reopened.

This is the last step of the triage process. The engineer is here only long enough to write and submit the resolution note and confirm the notification to the reporter.

## The Atmosphere

Conclusive. The decision has been made — the work is documentation and communication, not investigation. There is a moment of finality here: the issue will not require attention again unless something new surfaces. Whether the closure is Fixed or Cannot Reproduce, the engineer is done with this particular problem in its current form.

For a Fixed closure, the atmosphere is satisfied — the failure was real, found, and resolved. For a Cannot Reproduce closure, it is more ambivalent — the right thing was done, but the underlying issue may still exist somewhere, waiting for enough evidence to become reproducible.

## What Is Present Here

The resolution tracker with the close form open. The issue's full history: the original report, every comment, the severity decision, the reproduction attempt record, and (if applicable) the fix reference. The reporter notification draft, which the engineer reviews before confirming send.

`rule.reproduction-required` governs what resolution type can be selected. The tracker enforces this: if the issue has no `reproduced` outcome recorded, the Fixed option is not available.

## How You Arrive

You arrive from the investigation workspace when the investigation is complete. For the Fixed path, a fix has been verified against the reproduction steps. For the Cannot Reproduce path, reproduction has failed and the documentation is ready. In both cases, the decision is already made before you arrive here — this location is for execution, not deliberation.

## How You Leave

You do not leave. This is a terminal location. The issue is closed here and the triage journey ends. If the issue recurs, a new report is filed and a new triage journey begins — this one remains in the historical record.

## Connections

- Reached from: `{{connections.reached_from.0}}`
- Characters who visit: `{{connections.characters_who_visit.0}}`
- Objects present: `{{connections.objects_present.0}}`
- Rules in effect: `{{connections.rules_in_effect.0}}`
