```json
{
  "id": "object.issue-classifier",
  "type": "object",
  "version": "1.0",
  "status": "stub",
  "owned_by": "issue-triage",
  "tags": ["issue-triage"],
  "outcomes": {
    "severity-assigned": "a severity label has been applied to the issue and the reporter notified of expected response time",
    "critical-flagged": "issue has been classified as critical severity and a senior engineer has been paged",
    "standard-priority-set": "issue has been assigned a standard priority level and queued for investigation"
  }
}
```

The capability that assigns a severity level and issue type label to an incoming report, determining how urgently it must be handled.
