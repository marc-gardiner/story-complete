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
      "id": "assert.scenes-must-reference-rule",
      "type": "all_reference",
      "description": "Every scene must reference rule.test-rule in rules_in_effect.",
      "subjects": ["scene.scene-a", "scene.scene-b"],
      "field": "connections.rules_in_effect",
      "target": "rule.test-rule"
    }
  ]
}
```

# Universe: Test Product (Pass 4 all_reference fail)
