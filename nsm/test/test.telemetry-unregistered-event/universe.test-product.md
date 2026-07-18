```json
{
  "id": "universe.test-product",
  "type": "universe",
  "version": "1.0",
  "status": "active",
  "universe_role": "standard",
  "genre": "product-spec",
  "owned_by": "test"
}
```

# Universe: Test Product (telemetry fixture)

Declares `genre: product-spec` because the observability checks (BR-T1 unobservable
outcome, BR-T4 coverage summary) are opt-in per genre — `telemetry_binding_required`
defaults to `suppressed`, and only a genre that models a running product turns it on
(ADR 0008). A fixture that did not declare the genre would exercise nothing and pass
for the wrong reason.
