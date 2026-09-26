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

Purpose-built to exercise BR-S23. One scene writes `location` as a list, another writes
`context_refs` as a list, a third writes `connections` as a list, a fourth writes
`secondary_characters` as a bare string, a story writes `character` as a list, and an
eval_result writes `scene_id` as a list. Pass 1 must block on each, naming the field,
and Passes 2-4 must be skipped rather than crash (or spray bogus findings) on the bad
shape.
