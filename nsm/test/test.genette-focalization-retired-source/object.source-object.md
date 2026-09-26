```json
{
  "id": "object.source-object",
  "type": "object",
  "version": "1.0",
  "status": "deprecated",
  "owned_by": "test-harness",
  "tags": ["test-corpus"],
  "exposes": ["visible-outcome"],
  "outcomes": {
    "hidden-outcome": "internal match score detail not exposed to the scene character"
  }
}
```
# Object: Source Object (Retired, Test Fixture)

Deprecated (retired) object that still declares `exposes: ["visible-outcome"]`
and a `hidden-outcome` not surfaced there. A precondition sourcing a retired
object must not trigger genette.focalization-violation (BUG-C16) — a stub/
draft/retired source cannot hold anything accountable, the same standard the
sibling typed-precondition-outcome check (3.3) already applies.

Test fixture — not evaluated for prose quality.
