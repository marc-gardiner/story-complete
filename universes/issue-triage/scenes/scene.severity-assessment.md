```json
{
  "id": "scene.severity-assessment",
  "type": "scene",
  "version": "1.0",
  "status": "stub",
  "primary_character": "character.support-engineer",
  "location": "location.investigation-workspace",
  "object": "object.issue-classifier",
  "scene_type": "standard",
  "owned_by": "issue-triage",
  "tags": ["issue-triage"],
  "world_change": [
    {
      "id": "critical-flagged",
      "description": "issue has been classified critical and escalation has been triggered",
      "outcome_type": "state-change"
    },
    {
      "id": "standard-priority-set",
      "description": "issue has been assigned a standard priority level and queued for investigation",
      "outcome_type": "state-change"
    }
  ]
}
```

The engineer reads the report, applies severity criteria, and assigns a label — the outcome branches: critical issues escalate immediately, standard-priority issues join the investigation queue.
