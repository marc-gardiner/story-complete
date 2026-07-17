# ADR 0003 — An inform does not colour the result

**Status:** permanent · **Enforced by:** BR-G14 · **Shipped:** v0.4.0

## Decision

Three severities, two of which affect the result: `block` → FAIL and non-zero
exit; `warn` → WARN, exit unaffected; `inform` → prints as `[INFO]`, reported in
its own bucket, colours nothing. A run whose only findings are informs is a PASS.

## Why

An inform names an opportunity, not a defect — the SPIDR 1-dimension signal says
"no action required" in its own text. Several informs are guaranteed by
construction (a `self-model` or `test-fixture` universe always receives its role
INFORM), so folding informs into WARN meant those universes could never report
green — `three-pigs` reported WARN with zero warnings. A warn the author cannot
clear is one they stop reading, and then they stop reading the warns beside it
that meant something. Suppressing the advisory costs the information; letting it
colour the result costs the signal; a separate bucket costs neither.

## Consequences

- Fixtures assert informs as strictly as failures and warnings — nothing else would notice an inform that silently stopped being emitted, and several are load-bearing.
- This is ADR 0004 seen from the other side: silence must not overstate the guarantee; noise must not understate it. The result has to mean what it says.
