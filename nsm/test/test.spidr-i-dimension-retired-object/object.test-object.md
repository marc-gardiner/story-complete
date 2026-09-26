```json
{
  "id": "object.test-object",
  "type": "object",
  "version": "1.0",
  "status": "deprecated",
  "owned_by": "test-harness",
  "tags": ["test-corpus"],
  "connections": {
    "scenes": ["scene.iface-scene"],
    "depends_on": ["object.dependency"]
  }
}
```

# Object: Test Object (Retired, Test Fixture)

Deprecated (retired) object that still declares `depends_on`. A retired
object must not trigger the SPIDR I dimension when it is the object of a
scene (BUG-C14) — the I-dimension check must resolve the object through
`participates()`, the same way sibling Pass 3 checks treat a retired
reference as unable to satisfy anything live.
