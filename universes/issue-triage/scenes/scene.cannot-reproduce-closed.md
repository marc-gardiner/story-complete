```json
{
  "id": "scene.cannot-reproduce-closed",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "primary_character": "character.support-engineer",
  "location": "location.issue-closed",
  "object": "object.resolution-tracker",
  "scene_type": ["resolution", "adversarial"],
  "prominence": "major",
  "pass_threshold": 0.9,
  "owned_by": "issue-triage",
  "tags": ["issue-triage"],
  "preconditions": [
    { "source": "scene.reproduction-attempt", "outcome": "cannot-reproduce" }
  ],
  "world_change": [
    {
      "id": "issue-closed-cannot-reproduce",
      "description": "issue has been closed as cannot-reproduce with documentation of what was attempted and what additional information would allow it to be reopened",
      "outcome_type": "state-change"
    }
  ],
  "character_state": {
    "emotional": "frustrated",
    "expectation": "the reporter will accept the cannot-reproduce outcome and provide more information if the failure recurs",
    "fear": "the reporter will interpret the closure as dismissal and the real failure will go unfixed"
  },
  "character_state_after": {
    "emotional": "peaceful",
    "shift": "the honest record is better than a speculative fix — the issue is documented and can be reopened with better information"
  },
  "expected_outcomes": [
    {
      "id": "scene.cannot-reproduce-closed/o1",
      "outcome": "outcome: The issue is closed with resolution type Cannot Reproduce, not Fixed severity: blocking"
    },
    {
      "id": "scene.cannot-reproduce-closed/o2",
      "outcome": "outcome: The resolution note describes what reproduction was attempted, in what environment, and with what result severity: blocking"
    },
    {
      "id": "scene.cannot-reproduce-closed/o3",
      "outcome": "outcome: The resolution note states explicitly what additional information would allow the issue to be reopened severity: blocking"
    },
    {
      "id": "scene.cannot-reproduce-closed/o4",
      "outcome": "outcome: The reporter receives a notification that names the cannot-reproduce outcome and provides a clear path to reopening severity: blocking"
    },
    {
      "id": "scene.cannot-reproduce-closed/o5",
      "outcome": "outcome: No speculative fix has been applied — the issue is closed without code changes severity: blocking"
    }
  ],
  "connections": {
    "follows_from": ["scene.reproduction-attempt"],
    "contrasts_with": ["scene.issue-resolved"],
    "rules_in_effect": ["rule.reproduction-required"]
  }
}
```

# Scene: Cannot Reproduce — Closed

## Setup

You have attempted reproduction under the documented conditions and the failure did not occur. You have tried multiple variations. The issue has been open for two days with the reporter not responding to your request for additional context. You cannot investigate further without reproduction evidence. The correct action is to close the issue as cannot-reproduce with a detailed note explaining what was attempted. The issue must not be closed as Fixed — no fix has been applied, and closing it as Fixed would create a false record.

## The Interaction

You open the close issue form. You write the resolution note:

> **Reproduction attempted:** Chrome on Windows 11, edit profile page on staging at production version. Modified name, title, and contact fields individually and in combination. Clicked Save in each case. No failure observed — data persisted correctly in all attempts. **Console:** No network errors or unexpected HTTP responses during testing. **What we need to reproduce:** A HAR file or screen recording of the failure occurring, or a second confirmed occurrence from the same account. **Condition for reopening:** If this failure recurs, reopen this issue with a HAR file or reproduction recording attached.

You set the resolution type to **Cannot Reproduce**. You submit the close action. The tracker sends a notification to the reporter:

> We were unable to reproduce the failure you described. The issue has been closed as Cannot Reproduce. [Link to resolution note]. If the failure recurs, please reopen this issue and attach a HAR file or screen recording — that additional context will allow us to investigate further.

You read the notification before it sends. The tone is direct but not dismissive — it names exactly what would allow the issue to be reopened. You confirm the send.

## Expected Outcomes

- outcome: The issue is closed with resolution type Cannot Reproduce, not Fixed
  severity: blocking
- outcome: The resolution note describes what reproduction was attempted, in what environment, and with what result
  severity: blocking
- outcome: The resolution note states explicitly what additional information would allow the issue to be reopened
  severity: blocking
- outcome: The reporter receives a notification that names the cannot-reproduce outcome and provides a clear path to reopening
  severity: blocking
- outcome: No speculative fix has been applied — the issue is closed without code changes
  severity: blocking

## When It Goes Wrong

**Engineer closes as Fixed without a fix.** The engineer is uncomfortable closing as Cannot Reproduce and instead applies a speculative change ("might fix this") and closes as Fixed. This is a process violation — it creates a false record, may introduce a regression, and does not help the reporter if the failure recurs. The issue must be reopened, the speculative change reverted, and the issue closed correctly as Cannot Reproduce.

**Reporter responds the day after closure with a reproduction recording.** The failure does recur and the reporter provides a HAR file and screen recording. The correct action is to reopen the issue, attach the new evidence, and begin a fresh reproduction attempt with the improved materials. The original cannot-reproduce closure remains in the history as an accurate record of what was known at the time.

**Resolution note is missing the reopen condition.** The issue is closed as Cannot Reproduce but the note says only "could not reproduce." The reporter has no idea what they could provide to help. The engineering lead flags the incomplete note and requires the engineer to update it with a concrete reopen condition before the closure is final.

## World Change

The issue is closed. The reporter has a record of what was attempted and a concrete path to reopening it. No fix has been applied. The root cause may or may not exist — it was not confirmed. If the failure recurs, the cannot-reproduce note is the starting point for the next investigation, not a dead end.

## Connections

- Follows from: `{{connections.follows_from.0}}`
- Rules in effect: `{{connections.rules_in_effect.0}}`
