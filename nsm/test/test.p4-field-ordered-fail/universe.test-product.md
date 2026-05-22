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
      "id": "assert.ordered-threshold",
      "type": "field_ordered",
      "description": "pass_threshold must be strictly ascending across scenes in delivery order.",
      "subjects": ["scene.scene-a", "scene.scene-b"],
      "field": "pass_threshold"
    }
  ]
}
```

# Universe: Test Product (Pass 4 field_ordered fail)
