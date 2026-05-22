```json
{
  "id": "universe.test-product",
  "type": "universe",
  "version": "1.0",
  "status": "active",
  "universe_role": "standard",
  "genre": "product-spec",
  "owned_by": "test",
  "assertions": [
    {
      "id": "assert.outcome-absent",
      "type": "outcome_absent",
      "description": "scene.scene-a must NOT declare 'forbidden-outcome' in world_change.",
      "subject": "scene.scene-a",
      "outcome": "forbidden-outcome"
    }
  ]
}
```

# Universe: Test Product (Pass 4 outcome_absent fail)
