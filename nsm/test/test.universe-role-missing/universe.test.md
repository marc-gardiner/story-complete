```json
{
  "id": "universe.test",
  "type": "universe",
  "version": "1.0",
  "status": "active",
  "genre": "product-spec",
  "owned_by": "test"
}
```

# Universe: Test (missing universe_role fixture)

Universe node with no `universe_role` field. Since `universe_role` is required
for universe nodes (schema v1.5), Pass 1 must block with a missing required field error.
