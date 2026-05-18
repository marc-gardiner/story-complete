```json
{
  "id": "scene.cannot-reproduce-closed",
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
      "id": "issue-closed-cannot-reproduce",
      "description": "issue has been closed as cannot-reproduce with a note documenting what was attempted and what additional information would reopen it",
      "outcome_type": "state-change"
    }
  ],
  "connections": {
    "rules_in_effect": ["rule.reproduction-required"]
  }
}
```

The engineer closes the issue as cannot-reproduce, documents what reproduction was attempted, and records what information from the reporter would allow the issue to be reopened.
