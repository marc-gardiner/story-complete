```json
{
  "id": "story.violating-story",
  "type": "story",
  "version": "1.0",
  "status": "active",
  "story_type": "onboarding",
  "owned_by": "test-harness",
  "tags": ["test-corpus"],
  "character": "character.test-character",
  "scenes": ["scene.violating-scene"],
  "connections": {
    "follows_from": ["story.inbound-story"],
    "leads_to": [],
    "contrasts_with": [],
    "foreshadows": []
  }
}
```
# Story: Violating Story

An onboarding story (spine position 1) that declares follows_from
story.inbound-story (core-journey, spine position 3). This inverts the
Proppian sequence — the acquisition arc cannot precede the entry arc.

Triggers propp.sequence-violation block on this story.

Test fixture — not evaluated for prose quality.
