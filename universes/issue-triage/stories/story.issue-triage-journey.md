```json
{
  "id": "story.issue-triage-journey",
  "type": "story",
  "version": "1.0",
  "status": "active",
  "character": "character.support-engineer",
  "story_type": "core-journey",
  "scenes": [
    "scene.issue-intake",
    "scene.severity-assessment",
    "scene.reproduction-attempt",
    "scene.fix-applied",
    "scene.issue-resolved"
  ],
  "owned_by": "issue-triage",
  "tags": ["issue-triage", "happy-path"],
  "world_effects": [
    "the reported failure has been fixed and verified against confirmed reproduction steps",
    "the issue is closed with a complete record: root cause, fix reference, and reporter notification",
    "the fix is deployed to production"
  ],
  "emotional_arc": [
    {
      "scene": "scene.issue-intake",
      "beat": "orientation — the engineer picks up an unknown problem and finds enough to begin"
    },
    {
      "scene": "scene.severity-assessment",
      "beat": "commitment — a label is set and a response promise is made; the work is now real"
    },
    {
      "scene": "scene.reproduction-attempt",
      "beat": "confirmation — the failure appears on demand; the engineer now owns a provable problem"
    },
    {
      "scene": "scene.fix-applied",
      "beat": "resolution — the fix holds against the exact steps that broke it; the cause is understood"
    },
    {
      "scene": "scene.issue-resolved",
      "beat": "closure — the record is complete; the reporter knows what happened and why it will not recur"
    }
  ],
  "connections": {
    "foreshadows": ["story.cannot-reproduce-journey"]
  }
}
```

# Story: Issue Triage Journey

## The Journey

A support engineer picks up a reported failure from the queue: a form save action that silently discards data. They read the report, assign themselves the issue, and classify the severity before investigation begins. The severity label sets a response time commitment with the reporter.

With severity set, the engineer configures the reproduction environment and works through the reported conditions. The failure reproduces consistently — a save endpoint returning an empty response body where updated data should appear. The steps are documented and attached.

The root cause investigation follows from the reproduction evidence. A session flag regression in recent code is identified. A one-line fix is written and verified against the reproduction steps in staging. The failure no longer occurs.

The engineer closes the issue with a resolution note covering the root cause, the fix, and the deployment reference. The reporter receives a notification with the full record. The issue is closed.

## How We Know It Worked

- The issue has a severity label before any investigation begins
- Reproduction is confirmed and documented before the fix is written
- The fix is verified against the reproduction steps before closure
- The issue is closed as Fixed with a resolution note naming the root cause and fix reference
- The reporter is notified with a link to the resolution note

## Where It Can Go Wrong

**Severity is never set and investigation starts anyway.** The engineer skips classification and goes straight to reproduction. The reporter has no response time commitment. If the investigation takes longer than expected, there is no SLA to measure against and no record of when the failure was first classified.

**Fix is applied before reproduction is confirmed.** The engineer believes they know the cause from reading the report and applies a change without running the reproduction steps. The fix may address a different failure than the one reported. When the reporter confirms the issue is still occurring, the engineer has no documented baseline to compare against.

**Story collapses at the cannot-reproduce branch.** The reproduction attempt fails and the engineer has no path to a fix. This story terminates at `scene.reproduction-attempt` and the `story.cannot-reproduce-journey` takes over.

## Connections

- Foreshadows: `{{connections.foreshadows.0}}`
