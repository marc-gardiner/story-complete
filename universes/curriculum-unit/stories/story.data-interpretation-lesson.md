```json
{
  "id": "story.data-interpretation-lesson",
  "type": "story",
  "version": "1.0",
  "status": "stub",
  "character": "character.novice-learner",
  "story_type": "core-journey",
  "owned_by": "curriculum-unit",
  "entry_conditions": [
    { "source": "scene.foundations-mastery-check", "outcome": "mastery-demonstrated" }
  ],
  "scenes": [
    "scene.interpretation-concept-introduction",
    "scene.interpretation-mastery-check"
  ],
  "world_effects": [
    "character has engaged with Lesson 2 content",
    "character has completed the curriculum unit (if mastery-demonstrated) or requires remediation (if mastery-failed)"
  ],
  "tags": ["curriculum-unit"]
}
```

Lesson 2 — data interpretation. Only reachable after Lesson 1 mastery is demonstrated. The prerequisite chain is the defining structural feature of this universe.
