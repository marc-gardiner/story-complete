# ADR 0004 — The universe root is resolved, not assumed

**Status:** permanent · **Enforced by:** BR-G12 · **Shipped:** v0.2.0 · **Code:** `nsm/_root.py`

## Decision

The engine locates the universes it governs in this order: `--path` (explicit,
outranks everything) → `universes_root` in `.story-complete.toml`, found by
walking up from the working directory → `universes/` under the working directory
→ `universes/` beside the engine. Only the **anchor** is configurable; the
structure beneath it (one directory per universe; `characters/`, `scenes/`, …)
is the ontology and does not move.

**The failure mode is the rule:** a declared root that does not resolve — or
escapes the repository — is a hard stop (exit 2). Never a fallback to the
default; never a green run over zero universes.

## Why

A hardcoded `universes/` met Chronium's `universe/` layout: hooks matched no
files and exited successfully, so an author worked for an hour believing they
were being checked. A validator that silently checks nothing is worse than none,
because it is trusted. Demanding a repo restructure itself to suit the validator
is an adoption tax charged before the tool has shown value — so the anchor
adapts, and only the anchor.

## Consequences

- Every entrypoint (`nsm-validate`, `nsm-context`, `nsm-serialize`, `nsm-ratify`) and both hooks share one resolution — `nsm/_root.py` — so all agree on what they govern; `nsm-context root` prints what resolved.
- Exit codes are meaningful: 2 = the engine cannot tell you anything trustworthy about this repo; 1 = this repo has a problem.
