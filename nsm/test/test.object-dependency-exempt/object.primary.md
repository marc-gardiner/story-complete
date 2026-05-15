```json
{
  "id": "object.primary",
  "type": "object",
  "version": "1.0",
  "status": "active",
  "owned_by": "test",
  "connections": {
    "depends_on": ["object.support"],
    "scenes": ["scene.scene-a"]
  }
}
```
# Object: Primary (test fixture)

Primary capability object with a scene. Declares depends_on: [object.support],
which registers object.support as a dependency and exempts it from scene coverage.
