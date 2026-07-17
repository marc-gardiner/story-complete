# ADR 0001 — The determinism boundary

**Status:** permanent · **Enforced by:** `rule.determinism-boundary` (self-model), CLAUDE.md Rule #1

## Decision

No Claude API call exists outside a registered reasoning module
(`nsm/meta.reasoning-modules.yaml`). The graph parser, integrity checker, and
coverage tools are always deterministic.

## Why

An LLM reliably reverts to its training priors over any context it is given —
the documented "knowledge conflict" failure mode. Story Complete does not fight
that with prompting; it makes the typed graph the authority. When generated
output overrides the spine, the deterministic validator catches the resulting
violation and rejects it. The boundary is not a performance choice — it is what
makes the spine non-overridable (persuasion → enforcement).

## Consequences

- Pass 1–3 run on stdlib + PyYAML, no network, no keys — the local tier installs anywhere.
- LLM judgment (Pass 4 prose review, Marionette Layer 4) is registered, versioned, and eval-baselined; everything else is replayable.
- Any proposal that adds model judgment to a pass is a determinism-boundary change and needs this ADR revisited, not just a PR.
