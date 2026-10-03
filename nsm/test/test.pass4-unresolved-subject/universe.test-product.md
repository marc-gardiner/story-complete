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
      "id": "assert.typo",
      "type": "outcome_exists",
      "description": "scene.typoed (which does not exist) must declare 'required-outcome' in world_change.",
      "subject": "scene.typoed",
      "outcome": "required-outcome"
    }
  ]
}
```

# Universe: Test Product (Pass 4 outcome_exists fail)
