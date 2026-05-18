```json
{
  "id": "scene.issue-resolved",
  "type": "scene",
  "version": "1.0",
  "status": "stub",
  "primary_character": "character.support-engineer",
  "location": "location.issue-closed",
  "object": "object.resolution-tracker",
  "scene_type": "resolution",
  "owned_by": "issue-triage",
  "tags": ["issue-triage"],
  "world_change": [
    {
      "id": "issue-closed-resolved",
      "description": "issue has been fixed, fix has been verified against the reproduction steps, and the reporter has been notified",
      "outcome_type": "state-change"
    }
  ],
  "connections": {
    "rules_in_effect": ["rule.reproduction-required"]
  }
}
```

The engineer marks the issue resolved, attaches the fix reference, and notifies the reporter — the issue moves to its closed terminal state.
