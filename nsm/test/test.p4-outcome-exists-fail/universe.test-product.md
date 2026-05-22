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
      "id": "assert.outcome-exists",
      "type": "outcome_exists",
      "description": "scene.scene-a must declare 'required-outcome' in world_change.",
      "subject": "scene.scene-a",
      "outcome": "required-outcome"
    }
  ]
}
```

# Universe: Test Product (Pass 4 outcome_exists fail)
