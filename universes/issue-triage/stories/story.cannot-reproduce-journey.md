```json
{
  "id": "story.cannot-reproduce-journey",
  "type": "story",
  "version": "1.0",
  "status": "stub",
  "character": "character.support-engineer",
  "story_type": "recovery",
  "scenes": [
    "scene.issue-intake",
    "scene.severity-assessment",
    "scene.reproduction-attempt",
    "scene.cannot-reproduce-closed"
  ],
  "owned_by": "issue-triage",
  "tags": ["issue-triage"]
}
```

A support engineer takes an issue through intake and severity assessment, fails to reproduce the reported failure, and closes it honestly as cannot-reproduce with a note for the reporter.
