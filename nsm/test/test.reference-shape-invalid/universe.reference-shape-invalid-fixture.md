```json
{
  "id": "universe.reference-shape-invalid-fixture",
  "type": "universe",
  "version": "1.0",
  "status": "active",
  "owned_by": "fixture",
  "genre": "product-spec",
  "universe_role": "test-fixture"
}
```

# Universe: Reference Shape Invalid Fixture

Purpose-built to exercise BR-S23. One scene writes `location` as a list and another
writes `context_refs` as a list. Pass 1 must block on each, naming the field, and Passes
2-4 must be skipped rather than crash on an unhashable value.
