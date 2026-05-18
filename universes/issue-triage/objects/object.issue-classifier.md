```json
{
  "id": "object.issue-classifier",
  "type": "object",
  "version": "1.0",
  "status": "active",
  "owned_by": "issue-triage",
  "tags": ["issue-triage"],
  "outcomes": {
    "severity-assigned": "a severity label has been applied to the issue and the reporter notified of expected response time",
    "critical-flagged": "issue has been classified as critical severity and a senior engineer has been paged",
    "standard-priority-set": "issue has been assigned a standard priority level and queued for investigation"
  },
  "exposes": ["severity-assigned", "critical-flagged", "standard-priority-set"],
  "connections": {
    "scenes": ["scene.issue-intake", "scene.severity-assessment"],
    "rules": ["rule.severity-classification"]
  }
}
```

# Object: Issue Classifier

## What This Does

Applies a severity label (Critical, High, Medium, Low) to an incoming issue report, determines the corresponding SLA response window, notifies the reporter of the classification, and — for Critical issues — triggers an escalation page to a senior engineer. The classification uses a published rubric so that two engineers reading the same report reach the same tier.

The classifier produces exactly one severity outcome per issue: `severity-assigned` is always produced, with `critical-flagged` or `standard-priority-set` added depending on the tier. This ensures the downstream investigation always begins with a known urgency level and a committed response window.

## What It Does Not Do

The classifier does not investigate. It does not read the code, reproduce the failure, or determine root cause. It assigns a label based on the report's description and the rubric criteria — nothing more. If the description is insufficient to classify, the classifier produces a Needs Info status and defers classification until more information arrives.

It does not reclassify automatically. If new information changes the severity assessment, the engineer reclassifies manually and the audit trail records both the original and revised label.

## What It Depends On

A readable issue report. The classifier cannot function on a report with no description. It also depends on a maintained severity rubric — if the rubric criteria are ambiguous or out of date, the classifier produces inconsistent results across engineers.

## Connections

- Scenes: `{{connections.scenes.0}}`, `{{connections.scenes.1}}`
- Rules: `{{connections.rules.0}}`
