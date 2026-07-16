```json
{
  "id": "object.test-object",
  "type": "object",
  "version": "1.0",
  "status": "active",
  "owned_by": "test",
  "connections": {
    "scenes": ["scene.happy-path", "scene.adversarial"],
    "rules": ["rule.test-rule"]
  }
}
```

# Object: Test Object

Minimal object node for fixture use. Declares no `depends_on` — that would
trigger the SPIDR I dimension and add informs this fixture does not want to
reason about.
