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

Test fixture universe for milestone.forward-coherence validation.

This universe contains two scenes across two milestones (v1.0 and v1.1).
The consumer scene in v1.0 has a typed precondition sourcing from the
source scene in v1.1 — a forward-coherence violation.

The universe node's presence also triggers the milestone.boundary-report
INFORM (3.14) since 2+ distinct milestones exist.
