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
      "id": "assert.unique-threshold",
      "type": "field_unique",
      "description": "No two scenes should share the same pass_threshold value.",
      "subjects": ["scene.scene-a", "scene.scene-b"],
      "field": "pass_threshold"
    }
  ]
}
```

# Universe: Test Product (Pass 4 field_unique fail)
