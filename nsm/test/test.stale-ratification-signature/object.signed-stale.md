```json
{
  "id": "object.signed-stale",
  "type": "object",
  "version": "1.0",
  "status": "active",
  "owned_by": "fixture",
  "ratified": { "by": "Fixture Signer", "on": "2026-07-16", "sha": "0000000000000000000000000000000000000000000000000000000000000000" }
}
```

# Object: Signed Stale

The defect BR-S19 exists to catch. This node carries a `ratified` block whose `sha` does
not match the node's current content hash — the node was edited after it was signed, so
the file asserts a human approved this content, and this is not the content they
approved. Pass 1 must block, naming this node and the field `ratified.sha`.
