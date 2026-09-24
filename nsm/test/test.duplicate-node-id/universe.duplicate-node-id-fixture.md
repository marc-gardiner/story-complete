```json
{
  "id": "universe.duplicate-node-id-fixture",
  "type": "universe",
  "version": "1.0",
  "status": "active",
  "owned_by": "fixture",
  "genre": "product-spec",
  "universe_role": "test-fixture"
}
```

# Universe: Duplicate Node ID Fixture

Purpose-built to exercise BR-S22. Two scene files declare the same `id`, the shape a
universe has after a node file is copied and its prose edited before its `id`. The loader
must keep both and Pass 1 must block, naming both files.
