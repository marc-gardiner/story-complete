```json
{
  "id": "scene.complex-scene",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "test",
  "scene_type": ["happy-path", "adversarial"],
  "primary_character": "character.test-character",
  "location": "location.test-location",
  "object": "object.test-object",
  "preconditions": [
    {"id": "p1", "description": "first condition is satisfied"},
    {"id": "p2", "description": "second condition is satisfied"},
    {"id": "p3", "description": "third condition is satisfied"},
    {"id": "p4", "description": "fourth condition is satisfied"}
  ],
  "connections": {
    "rules_in_effect": ["rule.test-rule-a", "rule.test-rule-b", "rule.test-rule-c"]
  }
}
```
# Scene: Complex Scene

Minimal scene with object that has depends_on (I dimension), 4 preconditions (D dimension),
and 3 rules_in_effect (R dimension) — 3 SPIDR dimensions total for hard-block fixture use.
