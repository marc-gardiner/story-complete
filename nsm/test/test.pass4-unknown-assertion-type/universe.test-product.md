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
      "id": "assert.misspelled",
      "type": "outcome_exsits",
      "description": "scene.scene-a must declare 'required-outcome' in world_change — but its type is misspelt.",
      "subject": "scene.scene-a",
      "outcome": "required-outcome"
    }
  ]
}
```

# Universe: Test Product (Pass 4 outcome_exists fail)
