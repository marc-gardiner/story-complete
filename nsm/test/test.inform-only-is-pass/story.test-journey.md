```json
{
  "id": "story.test-journey",
  "type": "story",
  "version": "1.0",
  "status": "active",
  "owned_by": "test",
  "character": "character.test-character",
  "story_type": "core-journey",
  "scenes": ["scene.happy-path", "scene.adversarial"],
  "world_effects": ["the character has completed or been refused the interaction"],
  "connections": {
    "follows_from": [],
    "leads_to": [],
    "foreshadows": []
  }
}
```

# Story: Test Journey

Two scenes, one success and one failure, no dependencies. Every INVEST
criterion is satisfied deliberately: I (no `follows_from`), V (a happy-path
scene), E (`world_effects` declared), S (2 scenes, well under 7), T (an
adversarial scene). No SPIDR dimension is triggered: the object declares no
`depends_on`, the rule declares no `escalation_threshold`, no scene exceeds 3
preconditions, and no scene references more than 2 rules.

The result is a universe whose only Pass 3 finding is the `test-fixture` role
INFORM — which is emitted by construction and cannot be authored away.

## The Journey

Test fixture — not evaluated for prose quality.

## How We Know It Worked

Test fixture — not evaluated for prose quality.

## Where It Can Go Wrong

Test fixture — not evaluated for prose quality.

## Connections

Self-contained.
