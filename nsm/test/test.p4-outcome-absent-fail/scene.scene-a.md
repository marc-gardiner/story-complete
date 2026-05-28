```json
{
  "id": "scene.scene-a",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "test",
  "primary_character": "character.user",
  "location": "location.home",
  "object": "object.widget",
  "world_change": [
    {
      "id": "forbidden-outcome",
      "description": "An outcome the universe asserts must be absent from this scene."
    }
  ],
  "connections": {},
  "scene_type": [
    "threshold",
    "resolution",
    "adversarial"
  ]
}
```
# Scene: Scene A

world_change declares 'forbidden-outcome'. The outcome_absent assertion requires
this outcome to be absent — Pass 4 must block.
