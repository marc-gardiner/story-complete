```json
{
  "id": "location.conformance-check",
  "type": "location",
  "version": "1.0",
  "status": "active",
  "owned_by": "story-complete-team",
  "spine_function": "resolution",
  "system_state": "{ serialized_universe_present: true, implementation_artifacts_present: true, conformance_report_pending: true }",
  "tags": ["story-complete", "product-governance", "marionette"],
  "connections": {
    "reached_from": ["location.serialized-output"],
    "leads_to": ["location.authoring-environment"],
    "characters_who_visit": ["character.engineering-lead"],
    "objects_present": ["object.test-suite-validator"],
    "rules_in_effect": ["rule.determinism-boundary"]
  }
}
```

# Location: The Conformance Check

## What This Place Is

The conformance check is where the implementation meets the spec. The validation pipeline judges the spec against itself — is the graph internally coherent? This place asks the question the whole architecture exists to answer: **does the thing that was built match the thing that was specified?** In practice it is a CI job or a report endpoint, but the location is the state of proof. The serialized universe is on one side, the extracted implementation artifacts on the other, and Marionette between them.

This is the resolution point of the product's narrative spine. The engineering-lead's original lack — specs that drift silently from implementations, discovered in staging — is resolved here, or definitively not resolved. Both are valid endings; what this place forbids is not knowing.

## The Atmosphere

Like the validation pipeline, this place is terse. It reports per scene and per outcome: covered, passed, violated, or unknown. The deterministic layers speak with authority — a blocking finding is a fact about set membership, not an opinion — and they name the exact node, outcome, and gap. The semantic layer speaks differently: it suggests, it warns, it never blocks. The visitor always knows which voice is speaking.

Staleness has a presence here. A scene edited after its last eval run is not passing — it is *conformance unknown*, and the report says so. The place does not let an old proof stand in for a current one.

## What Is Present Here

The test suite validator (`object.test-suite-validator`) is the only object — the first Marionette arm. It reads the serialized universe, extracts the test manifest from the implementation (Layer 0 — never trusting a self-report), resolves coverage (Layer 2), matches assertions by stable outcome ID (Layer 3), and delegates semantic adequacy to the calling agent (Layer 4). It writes immutable `eval_result` nodes back into the universe when it is done.

## How You Arrive

You arrive from `location.serialized-output` carrying the validated, serialized universe — a universe that fails validation can never be a conformance baseline. You also need the other half: an implementation generated from the spec, with a runnable test suite. The engineering-lead typically arrives via CI, on every meaningful commit; the conformance check recurs where authoring happens once.

## How You Leave

On a clean report, you leave with proof — and the report is the artifact you carry out. On a violation, you leave toward `location.authoring-environment` with a precise, templated next instruction: which scene, which outcome, what gap. The feedback edge back into authoring is the closed loop — eval results are graph material, and the graph is where the correction lands.
