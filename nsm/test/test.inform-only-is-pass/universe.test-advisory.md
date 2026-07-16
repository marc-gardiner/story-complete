```json
{
  "id": "universe.test-advisory",
  "type": "universe",
  "version": "1.0",
  "status": "active",
  "owned_by": "test-harness",
  "tags": ["test-corpus"],
  "universe_role": "test-fixture",
  "genre": "product-spec"
}
```

Test fixture universe for BR-G14 — an advisory never colours the result.

`universe_role: test-fixture` guarantees exactly one Pass 3 INFORM by
construction: the role contract check always emits it, and no authoring
choice can remove it. That is the whole point of this fixture. It is not an
inform that happens to be here; it is one that cannot be got rid of.

Everything else in this universe is deliberately clean — happy-path and
adversarial scenes so INVEST T and BR-I6 are satisfied, `world_effects`
declared for INVEST E, one scene per SPIDR dimension threshold, no
`follows_from` so INVEST I stays quiet. So the run produces one inform, zero
warnings, zero blocks.

Under the old aggregation that universe reported `pass_3_result: warn`, and
there was nothing an author could do about it. The regression contract is
that it now reports `pass`, and that the inform is still emitted rather than
suppressed to get there.
