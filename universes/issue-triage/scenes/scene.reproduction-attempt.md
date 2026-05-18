```json
{
  "id": "scene.reproduction-attempt",
  "type": "scene",
  "version": "1.0",
  "status": "stub",
  "primary_character": "character.support-engineer",
  "location": "location.investigation-workspace",
  "object": "object.reproduction-environment",
  "scene_type": "standard",
  "owned_by": "issue-triage",
  "tags": ["issue-triage"],
  "world_change": [
    {
      "id": "reproduced",
      "description": "the failure has been confirmed in a controlled environment and steps are documented",
      "outcome_type": "verification"
    },
    {
      "id": "cannot-reproduce",
      "description": "the failure could not be triggered; additional information has been requested from the reporter",
      "outcome_type": "signal"
    }
  ],
  "connections": {
    "rules_in_effect": ["rule.reproduction-required", "rule.severity-classification"]
  }
}
```

The engineer configures the reproduction environment using the reporter's documented conditions and attempts to trigger the failure — the outcome is binary and determines which resolution path follows.
