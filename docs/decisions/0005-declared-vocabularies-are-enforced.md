# ADR 0005 — A declared vocabulary is an enforced one

**Status:** permanent · **Enforced by:** BR-S17 · **Shipped:** v0.3.0 (schema v1.11)

## Decision

Every header field with a controlled vocabulary appears as a row in
`meta.schema.yaml § enum_enforcement`, and Pass 1 checks the table generically —
there is no hand-written check per field. The only way to declare a vocabulary
without enforcement is to omit its row, and `tests/test_enum_registry_drift.py`
(BR-G13) asserts the mirrors (story-taxonomy, domain-vocabulary) are exact.

## Why

Three fields declared vocabularies nothing checked (`prominence`,
`world_change[].outcome_type`, `story_type`). The checks that consumed them
skipped values they did not recognise — so an invented value did not produce a
later error, it produced **no** error, permanently: the value survived, the
consuming check silently disabled itself, and the universe reported clean. A
declared vocabulary with no enum check is worse than no vocabulary, because the
validator's silence is read as approval (ADR 0002).

## Consequences

- Adding a vocabulary = one `enum_values` entry + one `enum_enforcement` row. No new code.
- Absence and invention are different failures: a missing `story_type` skips INVEST checks visibly; an invented one used to look exactly like success. Value checks block; presence rules stay per-field.
