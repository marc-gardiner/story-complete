```json
{
  "id": "universe.outcome-id-dup-fixture",
  "type": "universe",
  "version": "1.0",
  "status": "active",
  "owned_by": "fixture",
  "genre": "product-spec",
  "universe_role": "test-fixture"
}
```

# Universe: Outcome ID Duplicate Fixture

Purpose-built to exercise BR-S20's uniqueness clause. One scene declares two
`expected_outcomes[]` entries carrying the same `id`, so the join key is ambiguous —
Pass 1 blocks at the colliding entry.
