```json
{
  "id": "scene.scene-b",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "test",
  "primary_character": "character.user",
  "location": "location.home",
  "object": "object.widget",
  "pass_threshold": 0.7,
  "connections": {},
  "scene_type": [
    "threshold",
    "resolution",
    "adversarial"
  ]
}
```
# Scene: Scene B

pass_threshold 0.7 comes after 0.9 in the subjects list — not strictly ascending.
The field_ordered assertion must block on scene.scene-b.
