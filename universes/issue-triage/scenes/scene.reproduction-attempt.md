```json
{
  "id": "scene.reproduction-attempt",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "primary_character": "character.support-engineer",
  "location": "location.investigation-workspace",
  "object": "object.reproduction-environment",
  "scene_type": ["standard", "adversarial"],
  "prominence": "major",
  "pass_threshold": 0.9,
  "owned_by": "issue-triage",
  "tags": ["issue-triage"],
  "preconditions": [
    { "source": "scene.severity-assessment", "outcome": "severity-assigned" }
  ],
  "world_change": [
    {
      "id": "reproduced",
      "description": "the failure has been confirmed in a controlled environment, exact steps are documented, and the root cause is under investigation",
      "outcome_type": "verification"
    },
    {
      "id": "cannot-reproduce",
      "description": "the failure could not be triggered under the documented conditions; the reporter has been notified and asked for additional context",
      "outcome_type": "state-change"
    }
  ],
  "character_state": {
    "emotional": "curious",
    "expectation": "following the reporter's steps will trigger the failure",
    "fear": "the environment differs from the reporter's in some undocumented way and reproduction is impossible without more information"
  },
  "character_state_after": {
    "emotional": "confident",
    "shift": "the failure is real and documented — there is now a reliable path to a fix"
  },
  "expected_outcomes": [
    {
      "id": "scene.reproduction-attempt/o1",
      "outcome": "outcome: The reproduction environment matches the production version and the reporter's platform severity: blocking"
    },
    {
      "id": "scene.reproduction-attempt/o2",
      "outcome": "outcome: If the failure reproduces, the exact steps are documented and attached to the issue severity: blocking"
    },
    {
      "id": "scene.reproduction-attempt/o3",
      "outcome": "outcome: If the failure does not reproduce, the reporter is notified with a description of what was attempted and a request for additional context severity: blocking"
    },
    {
      "id": "scene.reproduction-attempt/o4",
      "outcome": "outcome: The outcome (reproduced or cannot-reproduce) is recorded in the tracker before investigation continues severity: blocking"
    },
    {
      "id": "scene.reproduction-attempt/o5",
      "outcome": "outcome: The engineer does not proceed to the fix path without first confirming reproduction severity: blocking"
    }
  ],
  "connections": {
    "follows_from": ["scene.severity-assessment"],
    "leads_to": ["scene.fix-applied", "scene.cannot-reproduce-closed"],
    "rules_in_effect": ["rule.reproduction-required", "rule.severity-classification"]
  }
}
```

# Scene: Reproduction Attempt

## Setup

You have a classified issue: High severity, data loss on the edit profile page save action, consistent frequency claimed by one reporter. You open the reproduction environment — a staging instance of the product at the same version running in production. You have the reporter's browser and OS. You do not yet have a named account to test against, so you will use a test account you control. You create a test profile and navigate to the edit profile page.

## The Interaction

You read the report's description once more to identify any detail that might be environment-specific. The reporter used Chrome on Windows 11. You match that. You fill out several profile fields — name, title, contact — values you did not previously have. You click Save. The page reloads. The fields display the original values. The data is gone. No error message appeared. No network error in the browser console. You repeat the attempt three times with different field values. The failure is consistent. You open a browser console during the fourth attempt and observe the network request: the save request returns HTTP 200 but with an empty response body where the updated profile data should appear. You screenshot the console output. You document the steps:

1. Navigate to edit profile page.
2. Modify any profile field.
3. Click Save.
4. Observe: page reloads, changes not persisted, no error displayed.

The reproduction environment version matches production exactly. The failure is confirmed. You update the issue status to **Reproduction Confirmed** and attach the steps and screenshot.

## Expected Outcomes

- outcome: The reproduction environment matches the production version and the reporter's platform
  severity: blocking
- outcome: If the failure reproduces, the exact steps are documented and attached to the issue
  severity: blocking
- outcome: If the failure does not reproduce, the reporter is notified with a description of what was attempted and a request for additional context
  severity: blocking
- outcome: The outcome (reproduced or cannot-reproduce) is recorded in the tracker before investigation continues
  severity: blocking
- outcome: The engineer does not proceed to the fix path without first confirming reproduction
  severity: blocking

## When It Goes Wrong

**Environment version mismatch.** The staging instance is running a newer build than production. The fix for an unrelated issue may have inadvertently patched or masked this one. The engineer cannot conclude cannot-reproduce from this result — the environment is invalid. The correct action is to provision a new staging instance at the exact production version before attempting reproduction again.

**Intermittent failure.** The failure reproduces twice out of five attempts. The correct action is to document the success and failure conditions carefully, note the intermittent pattern, mark the issue **Reproduced (Intermittent)**, and escalate — intermittent failures require a different investigation approach than consistent ones and should not proceed to a standard fix path without that note.

**Reproduction requires reporter credentials or data.** The failure only occurs on accounts with a specific data configuration the test account does not have. The engineer cannot reproduce with their own account. The correct action is to request read-only access to the reporter's account data or a sanitised data export — not to skip reproduction and proceed to speculation.

## World Change

The outcome of this scene is binary and determines which path follows. If reproduced: the failure is real, documented, and attributed to a specific request behaviour. Investigation may proceed. If cannot-reproduce: the issue is held and the reporter has been informed — no investigation proceeds until more information arrives.

## Connections

- Follows from: `{{connections.follows_from.0}}`
- Leads to: `{{connections.leads_to.0}}` (if reproduced), `{{connections.leads_to.1}}` (if cannot-reproduce)
- Rules in effect: `{{connections.rules_in_effect.0}}`, `{{connections.rules_in_effect.1}}`
