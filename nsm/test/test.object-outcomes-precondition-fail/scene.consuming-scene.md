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
      "outcome": "nonexistent-outcome"
    }
  ],
  "connections": {}
}
```
# Scene: Consuming Scene

Typed precondition requests "nonexistent-outcome" from object.prereq.
object.prereq.outcomes{} only contains "profile-saved" — "nonexistent-outcome"
is absent. Pass 3 must block via the object.outcomes resolution path.
