```json
{
  "id": "object.reproduction-environment",
  "type": "object",
  "version": "1.0",
  "status": "active",
  "owned_by": "issue-triage",
  "tags": ["issue-triage"],
  "outcomes": {
    "reproduced": "the reported failure has been confirmed in a controlled environment and steps are documented",
    "cannot-reproduce": "the reported failure could not be triggered under the documented conditions"
  },
  "exposes": ["reproduced", "cannot-reproduce"],
  "connections": {
    "scenes": ["scene.reproduction-attempt"],
    "rules": ["rule.reproduction-required"]
  }
}
```

# Object: Reproduction Environment

## What This Does

Provides a controlled instance of the product at the exact production version, configured to match the conditions described in the issue report. The engineer uses this environment to attempt to trigger the reported failure by following the reporter's documented steps. If the failure occurs, the engineer documents the exact reproduction steps and captures evidence (screenshots, console output, network traces). If it does not, the engineer documents what was attempted and what was found.

The output is binary: `reproduced` or `cannot-reproduce`. This outcome determines which path the triage process follows. `reproduced` allows investigation and fix to proceed. `cannot-reproduce` closes the issue without a fix, with documentation for reopening.

## What It Does Not Do

The reproduction environment does not guarantee the failure will occur even if the report is accurate. Environment differences — configuration, data state, session flags, browser version — may prevent reproduction even when the failure is real. The engineer must be rigorous about matching the reporter's described conditions before concluding cannot-reproduce.

The environment does not investigate root cause. It confirms or denies the existence of a failure under specific conditions. Root cause analysis happens after confirmation, using the reproduction steps as a guide.

## What It Depends On

A complete description of the failure conditions from the issue report: the affected surface, the action that triggered the failure, the reporter's platform, and if possible, the state of the account or data that was involved. Without this, the engineer cannot configure the environment to match the reporter's conditions. A reproduction attempt on a mismatched environment produces a result that cannot be trusted in either direction.

## Connections

- Scenes: `{{connections.scenes.0}}`
- Rules: `{{connections.rules.0}}`
