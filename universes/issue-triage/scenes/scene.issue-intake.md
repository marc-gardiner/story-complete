```json
{
  "id": "scene.issue-intake",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "primary_character": "character.support-engineer",
  "location": "location.issue-queue",
  "object": "object.issue-classifier",
  "scene_type": ["threshold", "happy-path"],
  "secondary_characters": ["character.issue-reporter"],
  "prominence": "major",
  "pass_threshold": 0.85,
  "owned_by": "issue-triage",
  "tags": ["issue-triage", "happy-path"],
  "world_change": [
    {
      "id": "issue-claimed",
      "description": "engineer has assigned the issue to themselves and has read the report in full",
      "outcome_type": "state-change"
    }
  ],
  "character_state": {
    "emotional": "inquisitive",
    "expectation": "the report will describe a specific failure I can investigate",
    "fear": "the description will be too vague to act on without going back to the reporter"
  },
  "character_state_after": {
    "emotional": "confident",
    "shift": "the failure is concrete enough to classify — there is a real starting point"
  },
  "expected_outcomes": [
    {
      "id": "scene.issue-intake/o1",
      "outcome": "outcome: The issue is assigned to the engineer and its status changes from New to In Progress severity: blocking"
    },
    {
      "id": "scene.issue-intake/o2",
      "outcome": "outcome: The engineer has read the full report and can summarise the claimed failure in one sentence severity: blocking"
    },
    {
      "id": "scene.issue-intake/o3",
      "outcome": "outcome: The engineer has identified what information is present and what is absent from the report severity: blocking"
    },
    {
      "id": "scene.issue-intake/o4",
      "outcome": "outcome: No severity label has been applied yet — that is the next scene severity: warning"
    }
  ],
  "connections": {
    "leads_to": ["scene.severity-assessment"],
    "rules_in_effect": ["rule.severity-classification"]
  }
}
```

# Scene: Issue Intake

## Setup

You are a support engineer. The issue queue shows three unassigned reports. You open the oldest one. The title reads: "Save button does nothing on the edit profile page — data is lost." The reporter is a customer account manager who filed it yesterday afternoon. The description includes a short paragraph, a browser and OS version, and a note that it happens "every time." There are no attachments. No reproduction steps are listed. You assign the issue to yourself.

## The Interaction

You read the report twice. The failure is specific: a form submission that silently discards input. The affected surface is named. The reporter characterised frequency as consistent. You note what is missing — no reproduction steps, no video, no second occurrence from another user — and flag those gaps as things you may need to request. You update the issue status from **New** to **In Progress** and add yourself as the assignee. The issue moves out of the unassigned column. You open a scratch note and write down the three things you know: the surface, the action, and the claimed frequency.

## Expected Outcomes

- outcome: The issue is assigned to the engineer and its status changes from New to In Progress
  severity: blocking
- outcome: The engineer has read the full report and can summarise the claimed failure in one sentence
  severity: blocking
- outcome: The engineer has identified what information is present and what is absent from the report
  severity: blocking
- outcome: No severity label has been applied yet — that is the next scene
  severity: warning

## When It Goes Wrong

**Report is a single sentence with no detail.** The description reads: "profile save broken." No surface, no frequency, no context. The engineer cannot identify what failure is being described. The correct action is to request clarification from the reporter before assigning — the issue stays in the queue with a **Needs Info** label and a comment asking for specifics.

**Duplicate report.** While reading, the engineer recognises this is the third report in two weeks describing the same failure on the same surface. The correct action is to link the new report to the earlier ones and route it to the engineer already working the original. The issue is not claimed independently.

## World Change

The issue is now in the engineer's active work. It has a status and an owner. The engineer has a working understanding of the claimed failure sufficient to classify it. No severity has been set — that constraint is not yet satisfied.

## Connections

- Leads to: `{{connections.leads_to.0}}`
- Rules in effect: `{{connections.rules_in_effect.0}}`
