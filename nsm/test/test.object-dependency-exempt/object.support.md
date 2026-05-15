```json
{
  "id": "object.support",
  "type": "object",
  "version": "1.0",
  "status": "active",
  "owned_by": "test",
  "connections": {}
}
```
# Object: Support (test fixture)

Support object with no scenes. It is referenced in object.primary's depends_on,
which makes it a dependency object. Dependency objects are exempt from the
"object without scene" coverage check — Pass 3 must not block or warn on this node.
