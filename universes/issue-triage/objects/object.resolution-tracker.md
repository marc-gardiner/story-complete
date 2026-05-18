```json
{
  "id": "object.resolution-tracker",
  "type": "object",
  "version": "1.0",
  "status": "active",
  "owned_by": "issue-triage",
  "tags": ["issue-triage"],
  "outcomes": {
    "issue-closed-resolved": "issue has been closed as resolved, fix reference is attached, and the reporter has been notified",
    "issue-closed-cannot-reproduce": "issue has been closed as cannot-reproduce with documentation of what was attempted and the reopen condition"
  },
  "exposes": ["issue-closed-resolved", "issue-closed-cannot-reproduce"],
  "connections": {
    "scenes": ["scene.fix-applied", "scene.issue-resolved", "scene.cannot-reproduce-closed"],
    "rules": ["rule.reproduction-required"]
  }
}
```

# Object: Resolution Tracker

## What This Does

Records the final disposition of an issue: the resolution type (Fixed or Cannot Reproduce), the resolution note (root cause, fix reference, or reproduction attempt summary), and the notification to the reporter. The tracker enforces `rule.reproduction-required` at the point of closure — the Fixed resolution type is only available if a `reproduced` outcome was recorded earlier in the triage chain.

The resolution note is the permanent record. It is the document a future engineer reads to understand what happened to this issue. The tracker does not write the note — the engineer does — but it requires that a note exist before closure is accepted.

On closure, the tracker sends a notification to the reporter. For Fixed: the resolution note link, the fix reference, and a confirmation that the fix is in production. For Cannot Reproduce: the description of what was attempted, and the specific information that would allow the issue to be reopened.

## What It Does Not Do

The tracker does not verify that the fix works. That is the reproduction environment's job. The tracker records that the engineer has certified the fix — it does not re-run the reproduction steps. If the engineer's certification is incorrect, the tracker closes the issue with incorrect information. The certification responsibility is the engineer's.

The tracker does not automatically reopen issues when the same failure recurs. A new occurrence is a new report. The cannot-reproduce resolution note is designed to make that new report easier to connect to this one — but the process requires a human to file the new report and reference the old closure.

## What It Depends On

A completed triage chain: a severity-assessed, investigation-attempted issue. The tracker will not accept a Fixed closure without a prior `reproduced` outcome on record. It will not accept any closure without a non-empty resolution note.

## Connections

- Scenes: `{{connections.scenes.0}}`, `{{connections.scenes.1}}`, `{{connections.scenes.2}}`
- Rules: `{{connections.rules.0}}`
