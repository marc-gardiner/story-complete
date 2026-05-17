```json
{
  "id": "story.inbound-story",
  "type": "story",
  "version": "1.0",
  "status": "active",
  "story_type": "core-journey",
  "owned_by": "test-harness",
  "tags": ["test-corpus"],
  "character": "character.test-character",
  "scenes": ["scene.inbound-scene"],
  "connections": {
    "follows_from": [],
    "leads_to": [],
    "contrasts_with": [],
    "foreshadows": []
  }
}
```
# Story: Inbound Story

A core-journey story (spine position 3) that story.violating-story incorrectly
follows_from. Being at a higher Proppian ordinal than onboarding, it should not
appear as a predecessor of an onboarding story.

Test fixture — not evaluated for prose quality.
