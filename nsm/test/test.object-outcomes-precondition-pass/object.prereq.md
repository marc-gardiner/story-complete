```json
{
  "id": "object.prereq",
  "type": "object",
  "version": "1.0",
  "status": "active",
  "owned_by": "test",
  "outcomes": {
    "profile-saved": "The user's profile data has been persisted",
    "profile-incomplete": "The user skipped required fields"
  },
  "connections": {}
}
```
# Object: Prereq

Source object with an outcomes{} map (no world_change). The consuming scene references
"profile-saved" as a typed precondition outcome. This object is declared as a
dependency of object.main so it is exempt from the scene coverage check.
