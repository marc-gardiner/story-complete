```json
{
  "id": "universe.test",
  "type": "universe",
  "version": "1.0",
  "status": "active",
  "genre": "product-spec",
  "universe_role": "warp-drive",
  "owned_by": "test"
}
```

# Universe: Test (invalid universe_role fixture)

Universe node with `universe_role: "warp-drive"` which is not in the allowed
set `["self-model", "standard", "test-fixture"]`. Pass 1 must block.
