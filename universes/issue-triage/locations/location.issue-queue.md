```json
{
  "id": "location.issue-queue",
  "type": "location",
  "version": "1.0",
  "status": "active",
  "owned_by": "issue-triage",
  "tags": ["issue-triage"],
  "system_state": { "issue_assigned": false, "severity_set": false },
  "connections": {
    "leads_to": ["location.investigation-workspace"],
    "characters_who_visit": ["character.support-engineer"],
    "objects_present": ["object.issue-classifier"],
    "rules_in_effect": ["rule.severity-classification"]
  }
}
```

# Location: Issue Queue

## What This Place Is

The shared backlog of unassigned issue reports. Every report that has been filed but not yet claimed lives here. Reports arrive in order of submission. The queue is visible to all engineers in the support rotation. An engineer's first act in the triage process is to open this queue, read what is waiting, and claim one.

This is not an active workspace — it is a waiting room. The issues here have no owner, no investigation in progress, no severity label. They are claims waiting to be examined.

## The Atmosphere

Depending on the time of week, the queue can feel routine or urgent. On a Monday morning after a release weekend, it may hold a dozen reports. On a quiet Thursday, two or three. The queue does not broadcast urgency — all unassigned reports look the same until they are read. The engineer must read before they can judge.

There is a mild ambient pressure here: reports that have been waiting represent commitments not yet made. An SLA clock does not start until an issue is claimed and classified, but the time between filing and pickup is visible to the reporter.

## What Is Present Here

All unassigned issue reports filed since the last triage pass. Each report shows a title, submission date, reporter identifier, and a short description excerpt. Severity has not been set. No investigation has begun. There is no indication of which reports are straightforward and which are complex — that distinction only emerges after reading.

The issue classifier is available here: the engineer reads the report and begins the classification process as they claim the issue.

## How You Arrive

You arrive at the issue queue at the start of a triage session. You open the queue as part of a regular rotation — either a scheduled daily triage slot or in response to a notification that new reports are waiting. You are not yet committed to any specific report. You survey what is available.

## How You Leave

You leave when you claim an issue. Claiming assigns the issue to you and removes it from the unassigned queue. The issue moves with you into the investigation workspace. The queue continues to exist after you leave — other engineers may still arrive to claim remaining reports.

You may also leave without claiming, if all waiting reports fall outside your rotation scope or have already been claimed by others.

## Connections

- Leads to: `{{connections.leads_to.0}}`
- Characters who visit: `{{connections.characters_who_visit.0}}`
- Objects present: `{{connections.objects_present.0}}`
- Rules in effect: `{{connections.rules_in_effect.0}}`
