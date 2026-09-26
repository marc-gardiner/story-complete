```json
{
  "id": "scene.test-scene",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "test",
  "primary_character": "character.user",
  "location": "location.home",
  "object": "object.widget",
  "pass_threshold": null,
  "connections": {}
}
```

# Scene: Test Scene (null pass_threshold fixture)

Scene with `pass_threshold: null`. The key is present but its value is null, which is
not a valid shape for a required-shaped numeric field — Pass 1 must block. An explicit
`null` is not equivalent to the field being absent: treating it as "absent" lets a
scene with a broken threshold validate clean and crash Continuity Layer 3 downstream
comparing `rate < None`.
