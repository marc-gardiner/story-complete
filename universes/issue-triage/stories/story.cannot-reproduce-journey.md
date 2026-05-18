```json
{
  "id": "story.cannot-reproduce-journey",
  "type": "story",
  "version": "1.0",
  "status": "active",
  "character": "character.support-engineer",
  "story_type": "recovery",
  "scenes": [
    "scene.issue-intake",
    "scene.severity-assessment",
    "scene.reproduction-attempt",
    "scene.cannot-reproduce-closed"
  ],
  "owned_by": "issue-triage",
  "tags": ["issue-triage"],
  "entry_conditions": [
    { "source": "scene.reproduction-attempt", "outcome": "cannot-reproduce" }
  ],
  "world_effects": [
    "the issue is closed as cannot-reproduce with a documented record of what was attempted",
    "the reporter has been given a concrete condition for reopening the issue",
    "no fix has been applied — the root cause remains unconfirmed"
  ],
  "emotional_arc": [
    {
      "scene": "scene.issue-intake",
      "beat": "orientation — the engineer picks up an unknown problem and finds enough to begin"
    },
    {
      "scene": "scene.severity-assessment",
      "beat": "commitment — a label is set and a promise made; the work is now real"
    },
    {
      "scene": "scene.reproduction-attempt",
      "beat": "dead end — the failure does not appear; the engineer has no provable problem to fix"
    },
    {
      "scene": "scene.cannot-reproduce-closed",
      "beat": "honest record — the engineer closes without a fix, but with a clear trail and a way back in"
    }
  ],
  "connections": {
    "follows_from": ["story.issue-triage-journey"],
    "contrasts_with": ["story.issue-triage-journey"]
  }
}
```

# Story: Cannot Reproduce Journey

## The Journey

A support engineer picks up the same reported failure and follows the same intake and severity classification steps. The severity label sets a response commitment. Investigation begins.

The reproduction attempt fails. The engineer has followed the documented conditions exactly, but the failure does not appear. They try variations. They request additional context from the reporter. No response comes. After two days, there is no path to a fix without evidence the failure is real.

The engineer closes the issue as cannot-reproduce. The resolution note documents exactly what was attempted and in what environment, and names the specific information — a HAR file or screen recording — that would allow the issue to be reopened. The reporter is notified with this information.

No fix has been applied. The closure is honest.

## How We Know It Worked

- The issue is closed with resolution type Cannot Reproduce, never Fixed
- The resolution note names what was attempted, what the result was, and what would allow reopening
- The reporter receives a notification with a concrete reopen path
- No speculative fix has been applied to the codebase
- The history shows the cannot-reproduce closure alongside the reproduction steps that were tried

## Where It Can Go Wrong

**Engineer closes as Fixed to avoid the cannot-reproduce conversation.** A speculative change is applied and the issue is closed as Fixed. This is a false record. If the failure recurs, the next engineer has incorrect information about what was done. The process requires cannot-reproduce to be recorded honestly even when it is uncomfortable.

**Reporter provides new evidence after closure.** The failure recurs and the reporter attaches a screen recording. The cannot-reproduce closure should be reopened cleanly — the resolution note already named this condition. The engineer has a fresh starting point with better evidence.

**Resolution note omits the reopen condition.** The issue is closed but the reporter has no path forward. The engineering process requires the reopen condition to be explicit — without it, the closure is incomplete regardless of whether the resolution type is correct.

## Connections

- Follows from: `{{connections.follows_from.0}}`
- Contrasts with: `{{connections.contrasts_with.0}}`
