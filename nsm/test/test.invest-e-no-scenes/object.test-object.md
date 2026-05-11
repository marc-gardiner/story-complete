```json
{
  "id": "object.test-object",
  "type": "object",
  "version": "1.0",
  "status": "active",
  "owned_by": "test",
  "connections": {
    "scenes": [],
    "rules": []
  }
}
```

# Object: Test Object

Minimal object node. No scenes — this will also trigger cov.object-happy-path (block) and every_object_has_scene. The primary test is invest.e-no-scenes on the story.
