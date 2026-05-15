```json
{
  "id": "object.main",
  "type": "object",
  "version": "1.0",
  "status": "active",
  "owned_by": "test",
  "connections": {
    "depends_on": ["object.prereq"],
    "scenes": ["scene.consuming-scene"]
  }
}
```
# Object: Main

Primary object exercised by the consuming scene. Declares depends_on: [object.prereq]
which exempts object.prereq from the scene coverage check.
