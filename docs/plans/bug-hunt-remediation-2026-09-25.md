# Bug-hunt remediation — 2026-09-25 (targeted sweep)

> **Status: both findings FIXED** on `fix/non-string-refs-and-context-refs` by BR-S23 (one Pass 1
> check, fixture `test.reference-shape-invalid`), repros un-gated. Deviation from the plan below:
> `context_refs` was **not** added to `meta.schema.yaml` — it is cross-cutting and already declared
> in `meta.variable-injection.yaml`, so its shape rule went there. The Pass 2 / `_variables.py`
> reads are unchanged: Pass 1 failing skips them.

**Scope:** `nsm/_variables.py` (named unswept by both prior hunts) and the Pass 2 code beside its
scene-reference reads. Deliberately narrow — the session was token-limited.
**Result:** 2 findings, both **verified** by a failing repro (6 parametrised cases). 0 code-read.
The count is what was found, not a target. Both are MEDIUM and share one class: the validator
raises a traceback instead of reporting a finding on a malformed header (same class as 08-28 BUG-A07).

## How to run the repros
Branch `chore/bug-hunt-repro-tests-2026-09-25`; file `tests/test_bughunt_repro_2026_09_25.py`
(reuses `tests/bughunt_gate.py`).

    STORYCOMPLETE_BUGHUNT=1 python -m pytest tests/test_bughunt_repro_2026_09_25.py -v   # 6 fail
    python -m pytest tests/ -q                                                            # green, 6 skipped

Per fix: fail -> fix -> pass -> delete `@bughunt` from that test -> run `tests/test_pass2.py` and
`python nsm/validate.py --test`.

## BUG-B01 (MEDIUM) — malformed `context_refs` crashes variable resolution
**Where:** `nsm/_variables.py:59` (`crefs = ...`), `:92-95` (`scope in crefs` / `nodes[crefs[scope]]`).
**Failure:** scene with `context_refs: ["foo"]` (or `"foo"`, or `{"foo": ["character.c"]}`) and prose
`{{foo.name}}` -> `TypeError` (list indices / string indices / unhashable list). Without the token
the same header validates. `context_refs` is not in `meta.schema.yaml` or checked by any pass.
**Repro:** `test_malformed_context_refs_is_a_finding_not_a_traceback[list|string|list-value]`.
**Fix:** after line 59, `if not isinstance(crefs, dict): crefs = {}` and, at the `scope in crefs`
branch, treat a non-string `ref` as unresolved. Either emit one Pass 2 warn ("context_refs must map
scope -> node ID") or fall through to the existing "scope not available" warn. Better: also add
`context_refs` to the schema as an optional object of string IDs so Pass 1 reports it (⚑ schema
change: version bump + self-model update per CLAUDE.md sequence).

## BUG-B02 (MEDIUM) — non-string scene reference crashes Pass 2
**Where:** `nsm/_pass2.py:132-137` (`_p2_check_scene_refs`): `ref not in nodes` on the raw value.
**Failure:** `"location": ["location.l"]`, `"object": {"id": "object.o"}`, or
`"primary_character": ["character.c"]` -> `TypeError: unhashable type`. No prose token needed.
The same raw-value `in nodes` idiom is in `_variables.py` lines 74, 78, 82, 86 (`ref in nodes`), so
fixing only Pass 2 leaves the variables copy live (they only run after Pass 2 passes, so lower priority).
**Repro:** `test_non_string_scene_reference_is_a_finding_not_a_traceback[...]`.
**Fix:** Pass 1 should reject a non-string value for these three fields (blocking finding); as
belt-and-braces guard the Pass 2 read with `isinstance(ref, str)`. Note BUG-A06 (null bindings)
touches the same three lines — fix together.

## Fix order
B02 first (crashes with no special prose, and A06 shares the lines), then B01.

## Ratchet
A test that feeds each scene reference field a list, dict and int and asserts no exception across
the whole validator (parametrised over field names from the schema) — makes the class permanent.

## Areas not swept
`nsm/_meta.py`, `tools/nsm_context.py`, `_rename.py`, `_ratify.py`, `_root.py`, and the
`_pass3_*` modules other than `_pass3_graph.py` remain as listed in the 2026-08-28 document.
Only `_variables.py` was read here. Not investigated: whether `{{tok}}` scanning inside fenced
code blocks in prose should be exempt (no evidence either way; not filed).

## Known-not-bugs
- `{{self.field}}` resolving when `field` is null/empty: the path exists; injection of empty values
  is an authoring concern, not a resolution failure.
- Single-segment `{{token}}` skipped: documented placeholder convention in the source comment.

## ⚑ Rulings needed
1. Add `context_refs` to `meta.schema.yaml` (proper fix for B01) or only harden the reader?
