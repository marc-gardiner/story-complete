```json
{
  "id": "scene.issue-resolved",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "primary_character": "character.support-engineer",
  "location": "location.issue-closed",
  "object": "object.resolution-tracker",
  "scene_type": ["resolution", "happy-path"],
  "prominence": "major",
  "pass_threshold": 0.9,
  "owned_by": "issue-triage",
  "tags": ["issue-triage", "happy-path"],
  "preconditions": [
    { "source": "scene.fix-applied", "outcome": "fix-verified" }
  ],
  "world_change": [
    {
      "id": "issue-closed-resolved",
      "description": "issue has been closed as resolved, fix reference is attached, and the reporter has been notified",
      "outcome_type": "state-change"
    }
  ],
  "character_state": {
    "emotional": "confident",
    "expectation": "closing the issue is a formality — the fix is already verified",
    "fear": "the reporter will report the issue recurs after the fix reaches production"
  },
  "character_state_after": {
    "emotional": "fulfilled",
    "shift": "the issue is closed with a complete record — reporter informed, fix traced, root cause documented"
  },
  "expected_outcomes": [
    {
      "id": "scene.issue-resolved/o1",
      "outcome": "outcome: The issue status changes to Closed with resolution type Fixed severity: blocking"
    },
    {
      "id": "scene.issue-resolved/o2",
      "outcome": "outcome: A resolution note is attached that describes the root cause, the fix, and the deployment reference severity: blocking"
    },
    {
      "id": "scene.issue-resolved/o3",
      "outcome": "outcome: The reporter receives a notification with the resolution note link severity: blocking"
    },
    {
      "id": "scene.issue-resolved/o4",
      "outcome": "outcome: The fix reference (PR or commit) is traceable from the closed issue severity: blocking"
    },
    {
      "id": "scene.issue-resolved/o5",
      "outcome": "outcome: The issue cannot be re-opened without a new failure report — the closed state is terminal unless the failure recurs severity: warning"
    }
  ],
  "connections": {
    "follows_from": ["scene.fix-applied"],
    "contrasts_with": ["scene.cannot-reproduce-closed"],
    "rules_in_effect": ["rule.reproduction-required"]
  }
}
```

# Scene: Issue Resolved

## Setup

The fix is verified. It has been deployed to production by the release process (or in some teams, directly by the engineer). You open the issue tracker. The status reads **Fix Verified**. You are ready to close it. Your close action must include a resolution note — a brief summary of what the failure was, what caused it, and what the fix was. This note is the permanent record. If this failure recurs or a similar report arrives, the resolution note is how the next engineer knows what was already tried.

## The Interaction

You open the close issue form in the tracker. You write the resolution note:

> **Root cause:** The profile save handler discarded the request body when the session had no active flag set — a regression from the session management change in the previous sprint. **Fix:** Added a conditional to the save handler to proceed with the request body regardless of session flag state. Verified against reproduction steps in staging. Deployed to production. **Reference:** PR #1042.

You attach the before-and-after console screenshots. You set the resolution type to **Fixed**. You submit the close action. The issue status changes to **Closed — Fixed**. The tracker sends a notification to the reporter: the issue they filed has been resolved, a fix is in production, and a link to the resolution note is included.

You read the notification draft before it sends. It is professional and specific — it names the fix, not just the closure. You confirm the send.

## Expected Outcomes

- outcome: The issue status changes to Closed with resolution type Fixed
  severity: blocking
- outcome: A resolution note is attached that describes the root cause, the fix, and the deployment reference
  severity: blocking
- outcome: The reporter receives a notification with the resolution note link
  severity: blocking
- outcome: The fix reference (PR or commit) is traceable from the closed issue
  severity: blocking
- outcome: The issue cannot be re-opened without a new failure report — the closed state is terminal unless the failure recurs
  severity: warning

## When It Goes Wrong

**Reporter disputes the resolution.** The reporter responds that the failure still occurs on their account after the fix. The engineer must treat this as a potential recurrence, not a disagreement. The correct action is to reopen the issue with the reporter's response attached, run the reproduction steps on the reporter's account, and confirm whether the fix held. A premature close followed by a reopening is a failure of the triage process — not a problem with the reporter.

**Resolution note is missing or vague.** The engineer closes with status Fixed but leaves the resolution note empty or writes "fixed bug." The tracker permits this but flags it as incomplete. The issue is closed but the resolution is not traceable. The engineering lead is notified and the note must be retroactively completed.

## World Change

The issue is closed. The reporter has a record of what happened. The fix is traceable to the issue. The root cause is documented for future reference. This is a terminal state — the issue does not re-enter the workflow unless the failure recurs and a new report is filed.

## Connections

- Follows from: `{{connections.follows_from.0}}`
- Rules in effect: `{{connections.rules_in_effect.0}}`
