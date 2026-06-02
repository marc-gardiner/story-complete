```json
{
  "id": "character.issue-reporter",
  "type": "character",
  "version": "1.0",
  "status": "active",
  "owned_by": "issue-triage",
  "tags": [
    "issue-triage"
  ],
  "connections": {
    "appears_in": [
      "story.issue-triage-journey",
      "story.cannot-reproduce-journey",
      "scene.issue-intake"
    ],
    "shares_scenes_with": [
      "character.support-engineer"
    ]
  },
  "aliases": [],
  "family_relationships": "none",
  "true_identity": "none",
  "backstory_source": "defined in universe authoring — no external source",
  "motivation_source": "defined in universe authoring — no external source"
}
```

# Character: Issue Reporter

## Who They Are

The issue reporter is a user — customer or internal colleague — who experienced a failure and took the time to file a report about it. They are not developers. They know what they saw and what they expected to happen. They do not know what a stack trace is, do not know which component caused the failure, and are not going to attach a HAR file unless told exactly what one is and how to generate it.

They have varying levels of patience. Some reporters check for updates daily and respond within hours. Others filed the report and have largely moved on — they will respond eventually but they are not waiting by their inbox. A small number will follow up with polite frustration if they receive no status update for several days.

They wrote the report because the failure cost them something — time, data, or trust in the product. The severity of that cost is not always visible in the words they chose. "Minor annoyance" and "critical blocker" can look identical in a one-sentence description.

## What They Want

Acknowledgement that their report was received and understood. A response that tells them something happened — not necessarily a fix, but a signal that someone looked at it. If the issue cannot be reproduced, they want to understand what was tried and what they can do to help. If the issue was fixed, they want to know what the fix was and whether it applies to their account.

They do not want to re-explain the issue to multiple people. They do not want a canned response. They want to feel like a human read their report.

## What Frustrates Them

Being told the issue cannot be reproduced when they know it happened. Being asked for information that was already in the report. Receiving a closure notification with no explanation of what was found. Having the issue reopened because the fix was incomplete, with no one acknowledging the regression. Watching days pass with no status update on a High-severity issue.

## How They Think

The reporter's mental model of the product is behavioural, not structural. They know what buttons they clicked and what they expected to happen. They do not think in terms of handlers, sessions, or network responses. When asked for "browser console output," they may not know what that is or where to find it. Instructions need to be concrete and non-technical.

They calibrate their patience against the severity of what they lost. A cosmetic bug earns patient waiting. Silent data loss earns a follow-up email.

## What They Fear Getting Wrong

Filing a report that is dismissed because it was not detailed enough. Providing incorrect information about their environment that leads the engineer down the wrong path. Pushing for escalation on something that turns out to be expected behaviour. Closing the browser tab before filing the report and losing the reproduction context.

## The Anti-Character

The issue reporter is **not** a tester or a QA engineer. They are not filing bug reports as part of a structured testing process. They are not expected to reproduce the failure on demand or to provide a minimal test case. They have no obligation to understand the codebase, the infrastructure, or the triage process. The support process must meet them where they are.

They are not adversarial. Even when a reporter is frustrated or impatient, they want the product to work. Their goal is the same as the engineer's: a system that behaves reliably.

## Connections

- Appears in: `{{connections.appears_in.0}}`, `{{connections.appears_in.1}}`, `{{connections.appears_in.2}}`
- Shares scenes with: `{{connections.shares_scenes_with.0}}`
