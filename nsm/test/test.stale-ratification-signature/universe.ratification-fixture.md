```json
{
  "id": "universe.ratification-fixture",
  "type": "universe",
  "version": "1.0",
  "status": "active",
  "owned_by": "fixture",
  "genre": "product-spec",
  "universe_role": "test-fixture"
}
```

# Universe: Ratification Fixture

Purpose-built to exercise BR-S19 and the signature-coverage inform. Three objects:
one signed and untouched (silent), one signed and then edited (blocks), one never
signed (silent). Because at least one node carries a valid signature, Pass 1 emits
the coverage inform on this universe node: 1 of 4 nodes signed.
