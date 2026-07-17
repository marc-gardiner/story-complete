```json
{
  "id": "universe.outcome-id-fixture",
  "type": "universe",
  "version": "1.0",
  "status": "active",
  "owned_by": "fixture",
  "genre": "product-spec",
  "universe_role": "test-fixture"
}
```

# Universe: Outcome ID Fixture

Purpose-built to exercise BR-S20 — the stable outcome ID contract. Two scenes:
one whose `expected_outcomes[]` carries a malformed `id` (blocks at Pass 1), and one
whose IDs are well-formed and unique (silent). The rule fires only where the optional
`expected_outcomes` field is present.
