```json
{
  "id": "object.prereq",
  "type": "object",
  "version": "1.0",
  "status": "active",
  "owned_by": "test",
  "outcomes": {
    "profile-saved": "The user's profile data has been persisted"
  },
  "connections": {}
}
```
# Object: Prereq

Declares outcomes{} with only "profile-saved". The consuming scene requests
"nonexistent-outcome" — which is NOT in this map. Pass 3 must block.
