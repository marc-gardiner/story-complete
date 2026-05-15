```json
{
  "id": "scene.consuming-scene",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "test",
  "primary_character": "character.user",
  "location": "location.home",
  "object": "object.main",
  "preconditions": [
    {
      "source": "object.prereq",
      "outcome": "profile-saved"
    }
  ],
  "connections": {}
}
```
# Scene: Consuming Scene

Typed precondition references outcome "profile-saved" from object.prereq.
object.prereq has no world_change[], so the validator uses the object.outcomes{}
resolution path. "profile-saved" is present in outcomes{} — Pass 3 must pass.
