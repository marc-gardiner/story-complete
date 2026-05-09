```json
{
  "id": "object.test-object",
  "type": "object",
  "version": "1.0",
  "status": "active",
  "owned_by": "test",
  "connections": {
    "scenes": ["scene.complex-scene"],
    "rules": ["rule.test-rule-a", "rule.test-rule-b", "rule.test-rule-c"],
    "depends_on": ["object.dependency"]
  }
}
```
# Object: Test Object

Object with depends_on declared — triggers SPIDR I dimension for fixture use.
