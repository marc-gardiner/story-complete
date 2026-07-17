```json
{
  "id": "scene.fix-applied",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "primary_character": "character.support-engineer",
  "location": "location.investigation-workspace",
  "object": "object.resolution-tracker",
  "scene_type": "standard",
  "prominence": "major",
  "pass_threshold": 0.9,
  "owned_by": "issue-triage",
  "tags": ["issue-triage", "happy-path"],
  "preconditions": [
    { "source": "scene.reproduction-attempt", "outcome": "reproduced" }
  ],
  "world_change": [
    {
      "id": "fix-verified",
      "description": "a fix has been applied, verified against the reproduction steps, and linked to the issue in the tracker",
      "outcome_type": "verification"
    }
  ],
  "character_state": {
    "emotional": "hopeful",
    "expectation": "the root cause is now understood and a targeted fix will hold",
    "fear": "the fix patches the symptom but the underlying cause produces a regression elsewhere"
  },
  "character_state_after": {
    "emotional": "confident",
    "shift": "the fix reproduces the expected outcome against the exact steps that previously demonstrated the failure"
  },
  "expected_outcomes": [
    {
      "id": "scene.fix-applied/o1",
      "outcome": "outcome: The fix is verified by running the original reproduction steps against the patched staging instance severity: blocking"
    },
    {
      "id": "scene.fix-applied/o2",
      "outcome": "outcome: The original failure no longer occurs \u2014 the save action persists data and the endpoint returns the correct response severity: blocking"
    },
    {
      "id": "scene.fix-applied/o3",
      "outcome": "outcome: The fix is linked to the issue in the tracker with a reference to the change and the root cause severity: blocking"
    },
    {
      "id": "scene.fix-applied/o4",
      "outcome": "outcome: The engineer has not closed the issue yet \u2014 Fix Verified is a staging-confirmed state, not a resolved state severity: warning"
    },
    {
      "id": "scene.fix-applied/o5",
      "outcome": "outcome: No obvious regression is introduced by the fix (related adjacent tests pass on the staging instance) severity: warning"
    }
  ],
  "connections": {
    "follows_from": ["scene.reproduction-attempt"],
    "leads_to": ["scene.issue-resolved"],
    "rules_in_effect": ["rule.reproduction-required"]
  }
}
```

# Scene: Fix Applied

## Setup

You have documented reproduction steps and a specific failure signal: the save endpoint returns HTTP 200 with an empty body instead of the updated profile data. You have investigated the root cause in the codebase: the profile save handler discards the request body when the user has no active session flag set — a regression introduced in a recent session management change. The fix is a one-line conditional. You have written the change and are ready to verify it against the reproduction steps before closing the issue.

## The Interaction

You deploy the fix to the staging instance. You run the reproduction steps exactly as documented: navigate to the edit profile page, modify a profile field, click Save. The page reloads. The modified field value is present. You run the steps twice more with different values and different field combinations. The fix holds in all three passes. You open the browser console during a fourth pass to verify the network response: the save endpoint now returns HTTP 200 with the updated profile data in the response body. You screenshot the console output confirming the corrected response.

You open the issue in the tracker and add a comment: the root cause, the fix location (file path and function name), and a link to the pull request. You attach the before-and-after console screenshots. You update the issue status to **Fix Verified**. You note that the fix has not yet been deployed to production — closure happens after deployment, in the next scene.

## Expected Outcomes

- outcome: The fix is verified by running the original reproduction steps against the patched staging instance
  severity: blocking
- outcome: The original failure no longer occurs — the save action persists data and the endpoint returns the correct response
  severity: blocking
- outcome: The fix is linked to the issue in the tracker with a reference to the change and the root cause
  severity: blocking
- outcome: The engineer has not closed the issue yet — Fix Verified is a staging-confirmed state, not a resolved state
  severity: warning
- outcome: No obvious regression is introduced by the fix (related adjacent tests pass on the staging instance)
  severity: warning

## When It Goes Wrong

**Fix holds in staging but the failure reoccurs in production.** A difference in production configuration (session flag values, data migration state, environment variable) means the root cause was only partially addressed. The engineer must not close the issue. It reverts to **In Progress** with a note explaining the staging/production divergence and a new reproduction attempt on a production-equivalent environment.

**Fix introduces a regression.** Verifying the fix against the reproduction steps reveals that an adjacent feature (profile read, account settings) now fails. The fix cannot proceed to production. The engineer must address the regression before the issue can be closed — the status remains **Fix In Progress**.

**Pull request review reveals a better fix.** A reviewing engineer identifies that the one-line conditional approach patches the symptom but the root cause is a flawed session management assumption shared across multiple handlers. Fixing only this handler leaves the others vulnerable. The scope of the fix must be agreed on before the issue can close. The engineer updates the tracker to reflect the broader scope finding.

## World Change

The fix exists and has been verified against the exact conditions that produced the failure. The issue can now be closed with a fix reference. The resolution scene requires this outcome — no issue may be closed as resolved without a verified fix linked to confirmed reproduction steps.

## Connections

- Follows from: `{{connections.follows_from.0}}`
- Leads to: `{{connections.leads_to.0}}`
- Rules in effect: `{{connections.rules_in_effect.0}}`
