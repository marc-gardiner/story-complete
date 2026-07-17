```json
{
  "id": "object.signed-valid",
  "type": "object",
  "version": "1.0",
  "status": "active",
  "owned_by": "fixture",
  "ratified": { "by": "Fixture Signer", "on": "2026-07-17", "sha": "bbe616556ff1215170ed4372e2c187a41c3b1f19437b4efd50147971639755dd" }
}
```

# Object: Signed Valid

The control that proves silence. This node was signed and has not been edited since:
its `ratified.sha` matches its current content hash. A valid signature is silent — the
check speaks only when the record and the content disagree.

It also proves the exclusions: the `sha` was computed with the `ratified` block and the
`status` field excluded, which is why writing the signature into this file did not
invalidate the signature being written.
