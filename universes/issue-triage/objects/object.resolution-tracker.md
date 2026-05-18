```json
{
  "id": "object.resolution-tracker",
  "type": "object",
  "version": "1.0",
  "status": "stub",
  "owned_by": "issue-triage",
  "tags": ["issue-triage"],
  "outcomes": {
    "issue-closed-resolved": "issue has been fixed, verified, and closed with a resolution note",
    "issue-closed-cannot-reproduce": "issue has been closed without a fix because reproduction was not achievable"
  }
}
```

The capability that records the final disposition of an issue — fix status, closure note, and notification to the reporter — and moves the issue to its terminal state.
