```json
{
  "id": "story.invented-story-type",
  "type": "story",
  "version": "1.0",
  "status": "active",
  "owned_by": "test",
  "character": "character.tester",
  "story_type": "exploratory",
  "scenes": ["scene.invented-vocabulary"]
}
```

# Story: Invented Story Type (test fixture)

`story_type: "exploratory"` is not registered in `meta.story-taxonomy.yaml`. Pass 1 must
block (BR-S17).

This is the most dangerous of the three unchecked fields, because its failure mode is not
"the value is ignored" but "the checks are skipped". `_pass3_propp` resolves a story's
Proppian ordinal by looking its `story_type` up in the spine table and `continue`s when the
lookup misses — so a story with an unregistered type was silently exempt from
`propp.sequence-violation` for its entire life. The author saw a green run and concluded
their arc ordering had been validated. It had not been examined.
