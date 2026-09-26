```json
{
  "id": "arc.test-arc",
  "type": "arc",
  "version": "1.0",
  "status": "active",
  "stories": ["story.retired-with-effects", "story.live-no-effects"],
  "owned_by": "test-harness",
  "tags": ["test-corpus"]
}
```

# Arc: Test Arc (Test Fixture)

Arc containing one deprecated story with stale `world_effects` and one live
story with none. DEEP-E must fire on the live story's absence of
`world_effects`, unmasked by the retired story's stale declaration (BUG-C11).
