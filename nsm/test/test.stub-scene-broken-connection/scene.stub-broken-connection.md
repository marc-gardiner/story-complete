```json
{
  "id": "scene.stub-broken-connection",
  "type": "scene",
  "version": "1.0",
  "status": "stub",
  "owned_by": "test-harness",
  "primary_character": "character.support-char",
  "location": "location.support-loc",
  "object": "object.support-obj",
  "tags": ["test-corpus"],
  "connections": {
    "follows_from": ["scene.does-not-exist"],
    "leads_to": [],
    "contrasts_with": [],
    "rules_in_effect": []
  }
}
```

# Scene: Stub Scene With a Broken Connection (Test Fixture)

This scene has `status: stub` and declares `connections.follows_from:
["scene.does-not-exist"]`, a reference to a node that does not exist. A stub scene has
no `primary_character`/`location`/`object` obligations, but its `connections` block is
still checked exactly as it is for a stub node of every other type (BUG-C03) — Pass 2
must block on the broken `follows_from` reference.
