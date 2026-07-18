# Decision Records

One short file per load-bearing decision. **This directory is the single home for
decision rationale.** Everywhere else — module docstrings, BUSINESS-RULES prose,
CHANGELOG entries, self-model prose — states the rule in a sentence or two and
links here. When you find the same story told at length in two places, the second
telling is the defect; move it here and link.

| ADR | Decision | Governs |
|---|---|---|
| [0001](0001-determinism-boundary.md) | The determinism boundary | Rule #1; every pass; reasoning-module registry |
| [0002](0002-absence-is-not-approval.md) | Absence is not approval | BR-S18, BR-G16, BR-G15 |
| [0003](0003-inform-does-not-colour-the-result.md) | An inform does not colour the result | BR-G14; severity model |
| [0004](0004-universe-root-is-resolved-not-assumed.md) | The universe root is resolved, not assumed | BR-G12; every entrypoint |
| [0005](0005-declared-vocabularies-are-enforced.md) | A declared vocabulary is an enforced one | BR-S17; enum_enforcement |
| [0006](0006-ratification-canonicalization.md) | The ratification canonicalization is permanent | BR-S19, BR-CT6; nsm/_canonical.py |
| [0007](0007-continuity-not-marionette.md) | The conformance arms are Continuity, not Marionette | Priority 7; Goal #9; BR-CT1…BR-CT7 |
| [0008](0008-every-outcome-is-load-bearing.md) | Every expected outcome is load-bearing | BR-T1 (retired), BR-T4, BR-CT3; schema v1.14 |
| [0009](0009-the-universe-graph-is-the-directory.md) | The universe graph is the directory, not an in-memory object | `object.universe-graph`; cancels the slice-3 `UniverseGraph` refactor |
