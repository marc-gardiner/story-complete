```json
{
  "id": "story.lesson-remediation",
  "type": "story",
  "version": "1.0",
  "status": "stub",
  "character": "character.novice-learner",
  "story_type": "recovery",
  "owned_by": "curriculum-unit",
  "entry_conditions": [
    { "source": "scene.foundations-mastery-failure", "outcome": "mastery-failed" }
  ],
  "scenes": [
    "scene.remediation-cycle",
    "scene.remediation-reassessment"
  ],
  "world_effects": [
    "character has completed a remediation cycle",
    "character holds a new mastery verdict — either mastery-demonstrated or mastery-failed again"
  ],
  "tags": ["curriculum-unit"]
}
```

The recovery path: what happens after a learner fails the mastery check. A mandatory re-engagement with the lesson content before a second attempt is permitted. Models the remediation-required rule as a first-class journey.
