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
      "id": "assert.exclusive-entry-scenes",
      "type": "mutual_exclusion",
      "description": "No story may contain both scene.scene-a and scene.scene-b — they are alternative entry points.",
      "nodes": ["scene.scene-a", "scene.scene-b"]
    }
  ]
}
```

# Universe: Test Product (3L2 mutual_exclusion fail)
