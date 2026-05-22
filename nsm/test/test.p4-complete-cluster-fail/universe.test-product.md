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
      "id": "assert.cluster",
      "type": "complete_cluster",
      "description": "scene.scene-a and scene.scene-b must each reference the other in contrasts_with.",
      "subjects": ["scene.scene-a", "scene.scene-b"],
      "via": "connections.contrasts_with"
    }
  ]
}
```

# Universe: Test Product (Pass 4 complete_cluster fail)
