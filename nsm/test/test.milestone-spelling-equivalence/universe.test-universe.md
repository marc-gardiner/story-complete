```json
{
  "id": "universe.test-universe",
  "type": "universe",
  "version": "1.0",
  "status": "active",
  "owned_by": "test-harness",
  "tags": ["test-corpus"],
  "universe_role": "standard",
  "genre": "product-spec"
}
```

Test fixture universe for the milestone spelling rule (BR-I17).

This universe holds two scenes in ONE milestone, spelled two ways (`v1` and
`v1.0`). The consumer's typed precondition sources from the other scene, so a
comparator that treats the spellings as different milestones would warn that the
source ships late, and would report two milestone boundaries instead of one.

