```json
{
  "id": "object.source-object",
  "type": "object",
  "version": "1.0",
  "status": "active",
  "owned_by": "test-harness",
  "tags": ["test-corpus"],
  "exposes": ["visible-outcome"],
  "outcomes": {
    "hidden-outcome": "internal match score detail not exposed to the scene character"
  }
}
```
# Object: Source Object

Object that declares `exposes: ["visible-outcome"]` — the character can only
observe `visible-outcome`. It also has an internal `hidden-outcome` in `outcomes`
that is not surfaced in `exposes`. A scene precondition that references
`hidden-outcome` violates Genette focalization.

Test fixture — not evaluated for prose quality.
