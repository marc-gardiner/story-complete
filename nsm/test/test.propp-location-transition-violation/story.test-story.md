```json
{
  "id": "story.test-story",
  "type": "story",
  "version": "1.0",
  "status": "active",
  "story_type": "core-journey",
  "owned_by": "test-harness",
  "tags": ["test-corpus"],
  "character": "character.test-character",
  "scenes": ["scene.test-scene-one", "scene.test-scene-two"],
  "world_effects": ["character has traversed the arc"]
}
```

# Story: Test Story

Core-journey story whose scene sequence moves backward through Proppian spine
locations: scene.test-scene-one is at location.test-acquisition (ordinal 3),
scene.test-scene-two is at location.test-departure (ordinal 2). The transition
from ordinal 3 to ordinal 2 triggers propp.location-transition-violation warn
on this story.

Test fixture — not evaluated for prose quality.
