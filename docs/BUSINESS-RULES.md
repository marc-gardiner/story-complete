# Story Complete — Business Rules Catalog

**Purpose:** Every enforceable rule in the Story Complete system — extracted from authoritative sources, organized by category, cross-walked to the regression test suite. This is the single place to understand what the validator enforces, where the rule is defined, and how it is tested. It states rules, not history: what changed and why lives in `docs/CHANGELOG.md`, `docs/decisions/` and `docs/plans/`.

**Status legend:** `ACTIVE` — enforced correctly · `GAP` — defined in source, check not yet implemented or lacks a dedicated fixture · `DISABLED` — implemented and kept, but switched off by a recorded decision: not enforced, and not required to have a covering fixture. Switching it back on is a decision, not a fix

**Authoritative sources** (protected files — see fence rules at bottom):
- `nsm/meta.schema.yaml` — schema, node types, field rules, integrity rules
- `nsm/meta.invest-gate.yaml` — INVEST quality gate specification
- `nsm/meta.spidr-gate.yaml` — SPIDR decomposition gate specification
- `nsm/meta.connection-types.yaml` — connection type semantics and integrity obligations
- `nsm/meta.story-taxonomy.yaml` — story/scene type registry
- `nsm/meta.genre-profiles.yaml` — genre-level check overrides
- `docs/PRINCIPLES.md` — foundational governance decisions

---

## Category 1 — Schema Conformance (Pass 1)

Rules enforced by field inspection of each node file. Pass 1 blocks on any violation. Where a rule says a field "may be absent", an absent field is not a finding: the engine reports what is missing but never treats silence as approval ([ADR 0002](decisions/0002-absence-is-not-approval.md)).

| BR ID | Validator Rule | Source | Sev | Condition | Fixture | Status |
|---|---|---|---|---|---|---|
| BR-S1 | required fields present | `meta.schema.yaml` § node_types | block | Any required header field absent from a node, **or present but empty** — `null`, `""` or whitespace only. A required field means a concrete value; a key alone does not satisfy it. An empty list or object is not caught here, since some required list fields (e.g. a stub story's `scenes`) may legitimately be empty. Pass 2 also reports an empty `primary_character`, `location`, `object`, story `character` or eval_result `scene_id` as an unresolvable reference | `test.schema-missing-required-field`, `test.schema-empty-required-field` | ACTIVE |
| BR-S2 | id prefix matches type | `meta.schema.yaml` § node_types | block | `id` does not start with the correct prefix for the node's declared `type` | `test.schema-wrong-id-prefix` | ACTIVE |
| BR-S3 | status valid enum | `meta.schema.yaml` § node_types | block | `status` not in `[stub, draft, active, deprecated]` | `test.schema-unknown-status` | ACTIVE |
| BR-S4 | rule.category valid enum | `meta.schema.yaml` § rule | block | `category` not in `[performance, security, accessibility, reliability, scalability, privacy, physics]` | `test.rule-invalid-enum` | ACTIVE |
| BR-S5 | rule.review_frequency valid enum | `meta.schema.yaml` § rule | block | `review_frequency` not in allowed values | `test.rule-invalid-enum` | ACTIVE |
| BR-S6 | universe.universe_role valid | `meta.schema.yaml` § universe | block | `universe_role` not in `[standard, test-fixture, self-model]` | (golden fixtures exercise all roles) | ACTIVE |
| BR-S7 | universe.genre valid | `meta.schema.yaml` § universe | block | `genre` not registered in `meta.genre-profiles.yaml` | `test.universe-invalid-genre` | ACTIVE |
| BR-S8 | character_gate references attribute | `meta.schema.yaml` § scene.character_gate | warn | `character_gate` value contains a character node ID instead of an attribute expression | `test.character-gate-id-reference` | ACTIVE |
| BR-S9 | pass_threshold in range | `meta.schema.yaml` § scene.pass_threshold | block | `pass_threshold` outside `[0.0, 1.0]` | `test.scene-invalid-pass-threshold` | ACTIVE |
| BR-S10 | character_state_after required with character_state | `meta.schema.yaml` § scene.character_state | warn | `character_state` declared but `character_state_after` absent | GAP: no dedicated fixture | GAP |
| BR-S11 | emotional vocabulary term valid | `meta.schema.yaml` § scene.character_state.emotional | warn | `character_state.emotional` or `character_state_after.emotional` not in `meta.emotion-vocabulary.yaml` | GAP: no dedicated fixture | GAP |
| BR-S12 | object.exposes subset of outcomes | `meta.schema.yaml` § object.exposes | block | `exposes` lists an outcome key not present in `outcomes{}` | DEPRECATED: inverse direction enforced by BR-N7 (Genette focalization); forward direction duplicates the guarantee with false-positive risk | DEPRECATED |
| BR-S13 | scene_type value registered | `meta.story-taxonomy.yaml` § scene_types | block | `scene_type` is present but contains a value not registered in `meta.story-taxonomy.yaml` | `test.schema-scene-type-invalid` | ACTIVE |
| BR-S14 | character provenance fields present | `meta.schema.yaml` § character.pass1_warn_required | warn | Any of `aliases`, `family_relationships`, `true_identity`, `backstory_source`, `motivation_source` absent from a character node | `test.character-missing-required-fields` | ACTIVE |
| BR-S15 | story structural fields present | `meta.schema.yaml` § story.pass1_required | block | `character` or `scenes` absent from a story node (`story_type` is authoring guidance, not enforced at Pass 1) | `test.story-missing-required-fields` | ACTIVE |
| BR-S16 | coverage_role value valid | `meta.schema.yaml` § scene.coverage_role | block | `coverage_role` is present but contains a value not in the schema enum (`happy-path`, `adversarial`, `edge-case`, `discovery`, `decision`) | `test.coverage-role-invalid-value` | ACTIVE |
| BR-S17 | every declared vocabulary is enforced | `meta.schema.yaml` § enum_values + § enum_enforcement; [ADR 0005](decisions/0005-declared-vocabularies-are-enforced.md) | block | Any header field listed in `enum_enforcement` carries a value not in its declared vocabulary. Covers `status`, `universe_role`, `rule.category`, `rule.review_frequency`, `coverage_role`, `scene_type` (BR-S3/S4/S5/S6/S13/S16 are enforced *through* this check), `scene.prominence`, `scene.world_change[].outcome_type`, `story.story_type` and the universe's `assertions[].type`. The guarantee is about the schema, not about particular fields: any field that declares a controlled vocabulary is enforced against it, and a new vocabulary is enforced by adding one row to `enum_enforcement` | `test.declared-enum-vocabulary`, `test.pass4-unknown-assertion-type` | ACTIVE |
| BR-S18 | node file header must parse | `meta.schema.yaml` § node_types + `CLAUDE.md` § File Naming Convention | block | A file whose name carries a node prefix (`scene.`, `character.`, `object.`, …) has no ` ```json ` header block, a header that is not valid JSON, a header that is not a JSON object, or a header with no `id`/`type`. The filename decides whether a file is a node, not its content: a file whose name carries no node prefix (`README.md`, planning docs) is not a node and is not checked | `test.unparseable-node-header` | ACTIVE |
| BR-S19 | a signature still matches the node it sits on | `meta.schema.yaml` § ratification_semantics | block | **DISABLED 2026-09-24 — not enforced; see the note below the table.** A node carries a `ratified` block whose `sha` does not match a content hash of the node computed with the `ratified` block excluded, or whose `sha` cannot be verified. An *absent* `ratified` block is not a violation: the node is unsigned | `test.stale-ratification-signature` | DISABLED |
| BR-S21 | an eval_result is immutable after it is written | `meta.schema.yaml` § eval_result | block | An `eval_result` node carries a `sealed` block whose `sha` does not match the node's current content hash — the run record was edited after it was written. An eval_result is evidence, not a design artefact: a new run writes a new node. An *absent* `sealed` block is not a violation. Uses the same `content_hash` and canonicalization as BR-S19 (`sealed` is excluded from the hash, as `ratified` is) | `test.eval-result-mutated` | ACTIVE |
| BR-S20 | outcome IDs are well-formed and unique | `meta.schema.yaml` § scene.expected_outcomes | block | A scene's `expected_outcomes[]` entry carries an `id` that is not of the form `{scene-id}/o{n}` (n a positive integer), or two entries in the same scene share an `id`. The suffix need not equal list position — the ID is stable under reordering and deletion. Fires only when the optional `expected_outcomes` field is present | `test.outcome-id-wellformed`, `test.outcome-id-duplicate` | ACTIVE |
| BR-S22 | node IDs are unique within a universe | `CLAUDE.md` § File Naming Convention | block | Two node files in one universe declare the same `id`. The loader keeps both and Pass 1 blocks on the later one in path order, naming both files | `test.duplicate-node-id` | ACTIVE |
| BR-S23 | reference-valued header fields have the shape the engine reads them with | `meta.schema.yaml` § scene; `meta.variable-injection.yaml` § context_refs | block | On a scene, `primary_character`, `location` or `object` is present and is not a string, or `secondary_characters` is not a list of strings. On a story, `character`, or on an eval_result, `scene_id`, is present and is not a string. On any node, `connections` is present and is not an object, or `context_refs` is present and is not an object whose values are all strings. `null` counts as absent; an empty or null required binding is BR-S1's. Checks the type only — whether the ID resolves is Pass 2's | `test.reference-shape-invalid` | ACTIVE |
| BR-S24 | a typed precondition names its outcome | `meta.schema.yaml` § scene.preconditions | block | A scene `preconditions[]` or story `entry_conditions[]` entry carries an `outcome` key that is `null`, blank or not a string. A prose precondition (`{condition: ...}`) or a source with no `outcome` key is a different, legitimate shape and is not checked. For a condition source, `outcome` repeats the condition's own name | `test.precondition-empty-outcome` | ACTIVE |

**BR-S19 is DISABLED (decided 2026-09-24).** Source control and a reviewed pull request already record who approved what, so the per-node signature is not enforced. `nsm-ratify` still writes and removes the `ratified` block, `nsm/_canonical.py` is unchanged (BR-S21 and BR-CT6 use it), and Pass 1 still accepts the field without verifying it. A universe carrying any `ratified` block gets one inform saying they are not checked, because a signature nothing checks must not read as an approval something checked. Switching it back on is a decision, not a fix. BR-S21 (`sealed` on eval_result) is a different rule — evidence immutability, not approval — and stays ACTIVE.

---

## Category 2 — Reference Resolution (Pass 2)

Rules enforced by resolving every node ID reference to an existing file. Pass 2 blocks when a referenced file does not exist.

| BR ID | Validator Rule | Source | Sev | Condition | Fixture | Status |
|---|---|---|---|---|---|---|
| BR-R1 | all connection references resolve | `meta.schema.yaml` § integrity_rules | block | Any node ID in any `connections` block does not resolve to an existing `.md` file | `test.broken-character-ref`, `test.broken-location-ref`, `test.broken-connection-ref`, `test.broken-story-character-ref` | ACTIVE |
| BR-R2 | eval_result.scene_id resolves | `meta.schema.yaml` § integrity_rules | block | `eval_result.scene_id` references a non-existent scene node | (exercised by golden fixtures) | ACTIVE |
| BR-R3 | secondary_characters are valid nodes | `meta.schema.yaml` § integrity_rules | block | Any ID in `secondary_characters[]` does not resolve to a character node | (exercised by golden fixtures) | ACTIVE |
| BR-R4 | stub in foreshadows — warn only | `meta.schema.yaml` § stub_semantics | warn | A stub node is referenced in `foreshadows` | `test.stub-in-foreshadows` | ACTIVE |
| BR-R5 | stub in active story scenes — block | `meta.schema.yaml` § stub_semantics | block | A stub scene appears in `scenes[]` of an `active` story | `test.stub-in-active-scenes` | ACTIVE |
| BR-R6 | stub in draft story scenes — warn | `meta.schema.yaml` § stub_semantics | warn | A stub scene appears in `scenes[]` of a `draft` story | `test.stub-in-draft-scenes` | ACTIVE |
| BR-R7 | stub in follows_from of active node — block | `meta.schema.yaml` § stub_semantics | block | A stub node is referenced in `follows_from` of an `active` node | (covered by active-story stub block) | ACTIVE |
| BR-R8 | unresolved variable token — warn | `meta.variable-injection.yaml` | warn | Prose contains `{{scope.field}}` token the source node does not declare | `test.unresolved-variable` | ACTIVE |

---

## Category 3 — Graph Integrity (Pass 3)

Semantic rules applied to the full scene/story graph after all references resolve. Pass 3 is skipped for stub nodes.

| BR ID | Validator Rule | Source | Sev | Condition | Fixture | Status |
|---|---|---|---|---|---|---|
| BR-I1 | scene preconditions satisfiable | `meta.schema.yaml` § integrity_rules | block | A typed precondition resolves against scenes earlier in the consuming story's `scenes[]`, **or** against any scene of a story transitively upstream via `follows_from` / `leads_to`. It fails when no such scene exists. Position is checked only within the consuming story — an upstream story is treated as wholly executed, since the graph carries no global scene ordering. In a universe whose genre declares `coherence_model: episodic`, stories may not depend on each other's outcomes and only the same-story chain resolves | `test.orphaned-precondition`, `test.cross-story-precondition-resolvable`, `test.cross-story-precondition-undeclared`, `test.cross-story-precondition-episodic` | ACTIVE |
| BR-I2 | no circular follows_from | `meta.schema.yaml` § integrity_rules | block | Any scene or story transitively follows from itself | `test.circular-follows-from`, `test.circular-story-follows-from` | ACTIVE |
| BR-I3 | every object has scene | `meta.schema.yaml` § integrity_rules | block | An object node exists but no scene exercises it (exception: dependency-only objects) | `test.object-without-scene`, `test.object-dependency-exempt` | ACTIVE |
| BR-I4 | every character has story | `meta.schema.yaml` § integrity_rules | block | A character node exists but appears in no story | `test.character-without-story` | ACTIVE |
| BR-I5 | contradictions block merge | `meta.schema.yaml` § integrity_rules | block | Two nodes connected by `contradicts` — neither may merge until resolved. Resolved means **both endpoints** carry a non-empty `resolution_note`; a blank, whitespace-only or `null` value does not count | `test.unresolved-contradiction`, `test.contradiction-empty-note`, `test.contradiction-one-sided-note`, `test.contradiction-resolved` | ACTIVE |
| BR-I6 | every object has adversarial scene | `meta.schema.yaml` § integrity_rules | warn | An object node has no scene with `coverage_role: adversarial` (legacy fallback: `scene_type: adversarial`; genre-gated: only fires when universe declares a genre) | `test.object-no-adversarial-scene` | ACTIVE |
| BR-I7 | every rule referenced by scene | `meta.schema.yaml` § integrity_rules | warn | A rule node is not referenced by any scene's `connections.rules_in_effect` | `test.rule-without-scene` | ACTIVE |
| BR-I8 | typed precondition outcome resolvable | `meta.schema.yaml` § integrity_rules | block | A typed `{ source, outcome }` precondition names an outcome not declared in the source's `world_change[]` or `outcomes{}` | `test.world-change-outcome-mismatch`, `test.world-change-outcome-resolvable`, `test.object-outcomes-precondition-pass`, `test.object-outcomes-precondition-fail` | ACTIVE |
| BR-I9 | world_change recommended on typed-precondition source | `meta.schema.yaml` § integrity_rules | warn | A scene is referenced as the `source` in a typed precondition but declares no `world_change` array | `test.world-change-missing-on-source` | ACTIVE |
| BR-I10 | story has threshold scene | `meta.schema.yaml` § integrity_rules | block | A story has no scene with `scene_type: threshold` (genre-gated) | `test.story-no-threshold-scene` | ACTIVE |
| BR-I11 | story has resolution scene | `meta.schema.yaml` § integrity_rules | block | A story has no scene with `scene_type: resolution` (genre-gated) | `test.story-no-resolution-scene` | ACTIVE |
| BR-I12 | interlude only at boundaries | `meta.schema.yaml` § integrity_rules | warn | A scene with `scene_type: interlude` appears in the middle of a story's `scenes[]` (not first or last) | `test.interlude-at-middle` | ACTIVE |
| BR-I13 | condition satisfiability traceable | `meta.schema.yaml` § integrity_rules | block | A condition node has no *participating* scene in `satisfied_by` — it declares none, or every scene it names is `stub`, `draft` or `deprecated` — so no live scene produces its world state. The finding names the non-participating scenes | `test.condition-no-satisfied-by`, `test.condition-satisfied-only-by-unauthored` | ACTIVE |
| BR-I14 | character_state_after required when state declared | `meta.schema.yaml` § integrity_rules | warn | `character_state` is declared without `character_state_after` | `test.character-state-missing-after` | ACTIVE |
| BR-I15 | emotional arc scenes have character_state | `meta.schema.yaml` § integrity_rules | warn | A story declares `emotional_arc` but a referenced scene lacks `character_state` | `test.emotional-arc-no-character-state` | ACTIVE |
| BR-I16 | emotional vocabulary term valid | `meta.schema.yaml` § integrity_rules | warn | `character_state.emotional` or `character_state_after.emotional` does not resolve to a term in `meta.emotion-vocabulary.yaml` | `test.emotional-vocabulary-invalid-term` | ACTIVE |
| BR-I17 | milestone forward coherence | `meta.schema.yaml` § integrity_rules; § scene.milestone | warn | A scene in milestone M has a typed precondition sourcing from a scene in milestone > M. Milestones are ordered by one rule everywhere (this check, the boundary report, `--as-of`); the format is defined on `scene.milestone` in the schema | `test.milestone-forward-coherence`, `test.milestone-spelling-equivalence` | ACTIVE |
| BR-I18 | QUS conflict-free candidate | `meta.schema.yaml` § integrity_rules | warn | Two scenes set the same `world_change[].sets` key to different values with no `contradicts` edge | `test.qus-conflict-candidate` | ACTIVE |
| BR-I19 | cross-story coherence — closed entry | Pass 3 cross-story checks | block | A downstream story requires a condition that a prior story's `world_change` permanently closes | `test.cross-story-closed-entry` | ACTIVE |
| BR-I20 | cross-story coherence — unreachable | Pass 3 cross-story checks | warn | A story has sourced entry conditions but no predecessor in the graph produces them | `test.cross-story-unreachable` | ACTIVE |
| BR-I21 | arc ordering undefined | Pass 3 arc checks | warn | An arc's stories declare no `follows_from` ordering between each other | `test.deep-p-no-ordering` | ACTIVE |
| BR-I22 | arc scope unestimateable | Pass 3 arc checks | warn | An arc's stories all lack `world_effects` | `test.deep-e-unestimateable-arc` | ACTIVE |
| BR-I23 | typed story entry condition resolvable | `meta.schema.yaml` § story.entry_conditions | block (genre-overridable via `precondition_satisfiability`, as BR-I8) | A story `entry_conditions[]` entry of the typed form `{ source, outcome }` names a `source` that is not a node in the universe, a source that does not participate (stub, draft, retired — it produces no world state), or an `outcome` the source does not declare in `world_change[]` (scene) or `outcomes{}` (object). The per-source outcome rule is BR-I8's, read through one shared function: a `condition.` source, or an object declaring no `outcomes`, accepts any outcome name. A prose entry (a string, or `{ source, condition }`) is not checked | `test.story-entry-condition-unresolved` | ACTIVE |

---

## Category 3b — Universe Assertions (Pass 4)

Rules enforced when the universe node's `assertions[]` are executed against the live node files. Pass 4 runs only after Pass 2 passes. The assertion `type` vocabulary is enforced at Pass 1 by BR-S17.

| BR ID | Validator Rule | Source | Sev | Condition | Fixture | Status |
|---|---|---|---|---|---|---|
| BR-A1 | an assertion's subjects resolve | `meta.schema.yaml` § universe.assertions | block | A universe assertion names a `subject`, a `subjects[]` entry or a `nodes[]` entry that is not a node in the universe. Reported against the universe node, naming the assertion and the missing ID; the assertion is not evaluated further for that ID | `test.pass4-unresolved-subject` | ACTIVE |

---

## Category 4 — INVEST Quality Gate (Pass 3)

Per-story checks against the INVEST criteria. Defined in `nsm/meta.invest-gate.yaml`. Genre overrides in `nsm/meta.genre-profiles.yaml`.

| BR ID | Validator Rule ID | Criterion | Source | Sev | Condition | Fixture | Status |
|---|---|---|---|---|---|---|---|
| BR-IV1 | `invest.i-dependent-story` | I — Independent | `meta.invest-gate.yaml` | warn | `connections.follows_from` non-empty | `test.invest-i-dependent` | ACTIVE |
| BR-IV2 | `invest.v-no-happy-path` | V — Valuable | `meta.invest-gate.yaml` | warn (genre-overridable via `happy_path_required`) | No scene in story has `coverage_role: happy-path` (legacy fallback: `scene_type` containing `happy-path` — deprecated compound convention, retained for pre-v1.10 nodes) | `test.invest-v-no-happy-path`, `test.coverage-role-invest` | ACTIVE |
| BR-IV3 | `invest.e-no-scenes` | E — Estimable | `meta.invest-gate.yaml` | block | `scenes[]` empty | `test.invest-e-no-scenes` | ACTIVE |
| BR-IV4 | `invest.e-no-world-effects` | E — Estimable | `meta.invest-gate.yaml` | warn | `world_effects` present-but-empty or absent (genre-gated for absent case) | `test.invest-e-no-world-effects-absent` | ACTIVE |
| BR-IV5 | `invest.s-oversized` | S — Small | `meta.invest-gate.yaml` | warn | `len(scenes[]) > 7` | `test.invest-s-oversized` | ACTIVE |
| BR-IV6 | `invest.t-no-adversarial` | T — Testable | `meta.invest-gate.yaml` | warn (genre-overridable via `adversarial_scene_required`) | No scene with `coverage_role: adversarial` and no `contrasts_with` pointing to one (legacy fallback: `scene_type` containing `adversarial` — deprecated compound convention, retained for pre-v1.10 nodes) | `test.invest-t-no-adversarial`, `test.coverage-role-invest` | ACTIVE |

---

## Category 5 — SPIDR Decomposition Gate (Pass 3)

Per-scene complexity signals aggregated to story-level splitting recommendations. Defined in `nsm/meta.spidr-gate.yaml`.

SPIDR is Mike Cohn's: **S**pike, **P**aths, **I**nterfaces, **D**ata, **R**ules. A spike has no structural signal, so S is Pass 4 only. Before SPIDR gate spec 2.0 the gate read P as Performance, and BR-SP1's quantitative-rule check counted as P; it now counts as R, because a measurable bound is a rule a first story can relax.

| BR ID | Validator Rule ID | Dimension | Source | Sev | Condition | Fixture | Status |
|---|---|---|---|---|---|---|---|
| BR-SP1 | `spidr.r-quantitative-rule` | R — Rules | `meta.spidr-gate.yaml` | inform | Any `rules_in_effect` entry references a participating rule with `escalation_threshold` declared | `test.spidr-r-quantitative` | ACTIVE |
| BR-SP2 | `spidr.i-interface-dependency` | I — Interfaces | `meta.spidr-gate.yaml` | inform | Scene's object declares non-empty `depends_on` | `test.spidr-story-hard-block` | ACTIVE |
| BR-SP3 | `spidr.d-many-preconditions` | D — Data | `meta.spidr-gate.yaml` | inform | `len(preconditions) > 3` | `test.spidr-d-many-preconditions` | ACTIVE |
| BR-SP4 | `spidr.r-multi-rule` | R — Rules | `meta.spidr-gate.yaml` | inform | `len(rules_in_effect) > 2` | `test.spidr-story-soft-block`, `test.spidr-story-hard-block` | ACTIVE |
| BR-SP5 | `spidr.story-1-dimension` | aggregate | `meta.spidr-gate.yaml` | inform | Exactly 1 of P/I/D/R triggered across story's scenes | `test.spidr-d-many-preconditions` | ACTIVE |
| BR-SP6 | `spidr.story-2-dimensions` | aggregate | `meta.spidr-gate.yaml` | warn | Exactly 2 of P/I/D/R triggered | `test.spidr-story-soft-block` | ACTIVE |
| BR-SP7 | `spidr.story-3plus-dimensions` | aggregate | `meta.spidr-gate.yaml` | block | 3 or more of P/I/D/R triggered | `test.spidr-story-hard-block` | ACTIVE |
| BR-SP8 | `spidr.p-multiple-paths` | P — Paths | `meta.spidr-gate.yaml` | inform | Scene leads to 2 or more participating scenes in the same story's `scenes[]` (`leads_to`, read from both ends of the edge, as the branching check reads it); a branch into another story is already split and does not count | `test.spidr-p-multiple-paths`, `test.spidr-p-retired-path` | ACTIVE |

---

## Category 6 — Narrative Integrity Framework (Pass 3)

Four narrative theory frameworks each govern exactly one structural relationship. Defined in `docs/PRINCIPLES.md` § Narrative Framework Responsibility Assignment; enforced by the `nsm/` narrative module layer.

| BR ID | Validator Rule ID | Framework | Source | Sev | Genre scope | Condition | Fixture | Status |
|---|---|---|---|---|---|---|---|---|
| BR-N1 | `propp.sequence-violation` | Propp | `docs/PRINCIPLES.md` | block | all | A `follows_from` chain places a story with higher Proppian spine ordinal before one with a lower ordinal | `test.propp-sequence-violation` | ACTIVE |
| BR-N2 | `propp.location-transition-violation` | Propp | `docs/PRINCIPLES.md` | warn | narrative only | Scene sequence visits a higher-ordinal spine location before a lower-ordinal one | `test.propp-location-transition-violation` | ACTIVE |
| BR-N3 | `propp.acquisition-outcome-required` | Propp | `docs/PRINCIPLES.md` | warn | product-spec only | Core-journey story has no scene with `outcome_type: signal` in `world_change` | `test.propp-acquisition-outcome-required` | ACTIVE |
| BR-N4 | `greimas.undeclared-actant-role` | Greimas | `docs/PRINCIPLES.md` | warn | all | Rule appears in a story's `rules_in_effect` without a declared `actant_roles` entry for that story | `test.greimas-undeclared-actant-role` | ACTIVE |
| BR-N5 | `greimas.opponent-without-mitigation` | Greimas | `docs/PRINCIPLES.md` | warn | all | Rule plays `Opponent` in `actant_roles` but declares no `mitigation` field | `test.greimas-opponent-no-mitigation` | ACTIVE |
| BR-N6 | `cov.signal-reaction-symmetry` | Dramatica | `docs/PRINCIPLES.md` | warn | product-spec only | Story contains a `signal` outcome in `world_change` but no scene declares an `explanation` outcome | `test.signal-reaction-asymmetry` | ACTIVE |
| BR-N7 | `genette.focalization-violation` | Genette | `docs/PRINCIPLES.md` | warn | all (opt-in) | Scene precondition references an outcome absent from the object's `exposes` list | `test.genette-focalization-violation` | ACTIVE |

---

## Category 7 — Telemetry / Instrumentation Registry (Pass 3)

Validates that structured telemetry references resolve to events declared in `nsm/meta.instrumentation-registry.yaml`, and that blocking outcomes are observable in production. Enforced by `nsm/_pass3_telemetry.py`. All checks are suppressed when no instrumentation registry exists for the universe; checks apply only to nodes that declare structured (non-prose) `expected_outcomes` or `success_criteria`. Severities are code-default — there are no telemetry override keys in `meta.genre-profiles.yaml`.

| BR ID | Validator Rule ID | Source | Sev | Condition | Fixture | Status |
|---|---|---|---|---|---|---|
| BR-T1 | `telemetry.unobservable-outcome` | `nsm/_pass3_telemetry.py` | — | **Retired by [ADR 0008](decisions/0008-every-outcome-is-load-bearing.md).** An outcome with no telemetry binding produces no per-outcome finding; it is a coverage fact, reported by BR-T4. The specifics are listed by `nsm-validate --telemetry-gaps`, in text or JSON | (superseded by BR-T4) | DEPRECATED |
| BR-T2 | `telemetry.unregistered-event` | `nsm/_pass3_telemetry.py` | warn | A scene's `expected_outcomes[i].telemetry.event` value is not present in `meta.instrumentation-registry.yaml` | `test.telemetry-unregistered-event` | ACTIVE |
| BR-T3 | `telemetry.success-criteria-unregistered` | `nsm/_pass3_telemetry.py` | warn | A story's `success_criteria[i].event` (where `measurement: telemetry`) is not present in the instrumentation registry | `test.telemetry-success-criteria-unregistered` | ACTIVE |
| BR-T4 | `telemetry.coverage-report` | `nsm/_pass3_telemetry.py` | inform | Universe-level summary: proportion of all `expected_outcomes` carrying a telemetry binding; emitted whenever the universe declares at least one structured outcome ([ADR 0008](decisions/0008-every-outcome-is-load-bearing.md)) | `test.telemetry-unobservable-outcome`, `test.telemetry-unregistered-event` (instrumentation inform line) | ACTIVE |

---

## Category 8 — Connection Governance

Rules governing the meaning and validity of typed edges between nodes. Defined in `nsm/meta.connection-types.yaml`.

| BR ID | Rule | Source | Sev | Condition | Fixture | Status |
|---|---|---|---|---|---|---|
| BR-C1 | follows_from chains must be satisfiable | `meta.connection-types.yaml` | block | Source's `world_change` does not cover consumer's `preconditions` | `test.orphaned-precondition` | ACTIVE |
| BR-C2 | no circular follows_from | `meta.connection-types.yaml` | block | Transitive follows_from loop detected | `test.circular-follows-from` | ACTIVE |
| BR-C3 | contrasts_with requires 2+ shared elements | `meta.connection-types.yaml` | warn | contrasts_with pair shares fewer than 2 of: character, location, object | `test.contrasts-with-insufficient-shared` | ACTIVE |
| BR-C4 | parallel and follows_from cannot coexist | `meta.connection-types.yaml` | warn | Same node pair has both `runs_parallel_to` and `follows_from` | `test.parallel-follows-from-coexist` | ACTIVE |
| BR-C5 | contradicts blocks merge | `meta.connection-types.yaml` | block | Unresolved `contradicts` edge — see `rule.contradiction-must-resolve` | `test.unresolved-contradiction` | ACTIVE |
| BR-C6 | foreshadows targets are warnings, not errors | `meta.connection-types.yaml` | warn | `foreshadows` target does not exist | (covered by stub tests) | ACTIVE |
| BR-C7 | rules_in_effect > 2 triggers SPIDR R | `meta.connection-types.yaml` | inform | Scene references more than 2 rules | `test.spidr-story-soft-block`, `test.spidr-story-hard-block` | ACTIVE |
| BR-C8 | unknown connection type key | `meta.connection-types.yaml` § connection_types | warn | A key in a node's `connections` block is not registered in `meta.connection-types.yaml` and is not a known structural field | `test.schema-unknown-connection` | ACTIVE |

---

## Category 9 — Node Lifecycle

Rules governing how a node's `status` changes what the validator asks of it. Two lifecycle
ends are modelled: **stub** (not yet authored) and **deprecated** (retired). Both carry
nothing assertable, and the rules below say so in the same shape at each end. Defined in
`nsm/meta.schema.yaml` § stub_semantics and § deprecated_semantics.

| BR ID | Rule | Pass | Sev | Condition | Fixture | Status |
|---|---|---|---|---|---|---|
| BR-ST1 | stub passes Pass 1 with warn | 1 | warn | Any node with `status: stub` | (all stub fixtures) | ACTIVE |
| BR-ST2 | stub in foreshadows — warn | 2 | warn | Stub referenced in `foreshadows` | `test.stub-in-foreshadows` | ACTIVE |
| BR-ST3 | stub in follows_from of active node — block | 2 | block | Stub referenced in `follows_from` of an active node | `test.stub-in-active-scenes` (indirect) | ACTIVE |
| BR-ST4 | stub in scenes[] of active story — block | 2 | block | Stub scene in `scenes[]` of an active story | `test.stub-in-active-scenes` | ACTIVE |
| BR-ST5 | stub in scenes[] of draft story — warn | 2 | warn | Stub scene in `scenes[]` of a draft story | `test.stub-in-draft-scenes` | ACTIVE |
| BR-ST6 | stubs excluded from Pass 3 | 3 | — | Stub nodes skip all semantic graph checks | (all stub fixtures) | ACTIVE |
| BR-DP1 | deprecated excluded from Pass 3 | 3 | — | Deprecated nodes skip all semantic graph checks, in both directions: a deprecated node is not *held to* a check (a retired object no longer needs a scene), and it does not *satisfy* one for anything still live (a retired scene no longer counts as coverage for an active object) | `test.deprecated-object-no-scene`, `test.deprecated-scene-not-coverage` | ACTIVE |
| BR-DP2 | active node references deprecated node — warn | 2 | warn | An `active` node holds a structural reference to a `deprecated` node (scene → object/location/character, story → `scenes[]`, object → `depends_on`, condition → `satisfied_by`). Retirement is not complete until nothing active references the node; the warning is the burn-down list. Warn, never block: blocking would force every reference to be removed *before* the node could be marked retired. A deprecated node referencing another deprecated node is consistent retirement and is silent | `test.active-references-deprecated` | ACTIVE |

---

## Category 9b — Graph-Mediated Writes

Rules governing the engine's *write* operations — the ones that change the graph's shape
rather than record a fact about a node. `nsm-ratify` and the eval-writer write facts;
`nsm-rename` restructures. These rules describe a *preferred* path, not an exclusive one: a
hand edit or a merge resolution reaches the repository without passing any API, so the
validator remains the gate. What a graph-mediated write guarantees is that its own edits
are atomic and complete.

| BR ID | Rule | Sev | Condition | Fixture | Status |
|---|---|---|---|---|---|
| BR-W1 | A rename re-points every reference or performs none | block | `nsm-rename` rewrites the node's file, its `id`, and every reference to it across the universe as one operation. Every refusal (unknown id, target id already taken, changed type prefix, non-kebab-case name, an unreadable node mentioning the id) happens before any byte is written, and a write that fails partway is rolled back. Completeness is verified from disk afterwards, not assumed. References are found by a structural walk of every header, not by edges: `applies_to`, `assertions[].subject` / `subjects[]` / `target` and `depends_on` hold node IDs but produce no edge. Node IDs in prose are reported, never rewritten | `tests/test_rename.py` | ACTIVE |
| BR-W2 | A write may not forge an approval | block | A rename changes node content, invalidating any `ratified` signature on the renamed node and on every node referencing it (BR-S19). The operation reports the invalidated signatures by name and never renews them — renewing is a human decision | `tests/test_rename.py` | ACTIVE |
| BR-W4 | A write must re-point derived identifiers, not only references | block | An outcome id is `{scene-id}/o{n}` (BR-S20) — derived from the node id rather than a reference to it. A rename re-points the `{old-id}/` prefix wherever it appears, so outcome ids follow the node they belong to | `tests/test_rename.py` | ACTIVE |
| BR-W3 | A write may not reformat what it did not change | block | A rename edits the header text surgically and does not re-serialize the header. Output is byte-for-byte identical outside the changed references, including line endings | `tests/test_rename.py` | ACTIVE |

---

## Category 10 — Governance Rules

Process and architectural rules that cannot be machine-enforced by the validator. Authoritative source: `docs/PRINCIPLES.md` and `CLAUDE.md`.

| BR ID | Rule | Source | Machine-enforced | Notes |
|---|---|---|---|---|
| BR-G1 | Determinism boundary — no LLM calls in Pass 1-3 | `docs/PRINCIPLES.md`, `CLAUDE.md` | Partially (dependency isolation) | See `rule.determinism-boundary` |
| BR-G2 | Scenes are the fixtures — no separate fixture files | `docs/PRINCIPLES.md`, `CLAUDE.md` | No | Human/PR review |
| BR-G3 | Rules govern objects — `applies_to` on rule nodes, not inline on objects | `CLAUDE.md` | No | Human/PR review |
| BR-G4 | Contradictions must be resolved before merge | `CLAUDE.md` | Yes — BR-I5, enforced at merge by the CI gate | See also `rule.contradiction-must-resolve`. BR-I5 is a blocking Pass 3 finding, so the `action.yml` status check fails; branch protection marking that check required is what makes the PR unmergeable rather than merely red |
| BR-G5 | Meta files are the source of truth — never infer schema from examples | `CLAUDE.md` | No | Authoring discipline + file protection hook |
| BR-G6 | World changes must be satisfiable — every precondition must be producible by some prior scene | `CLAUDE.md` | Yes — BR-I1 | |
| BR-G7 | Graph flatness over permutative branching — use condition nodes, not path explosion | `CLAUDE.md` | No | See `rule.graph-flatness` |
| BR-G8 | Documentation drives schema. Schema drives validator. Validator drives reference universes. | `docs/ROADMAP.md` Goal 13 | Partially (health-check protocol) | No automated cross-layer drift detection yet — ROADMAP Goal 13 |
| BR-G9 | Any PR touching a schema layer must update all downstream layers | `docs/ROADMAP.md` Goal 13 | No | CONTRIBUTING.md checklist — built, see § Schema Version Changes |
| BR-G11 | Gate specs and gate code must not diverge | `docs/ROADMAP.md` Goal 13 | Yes — `tests/test_gate_drift.py` | `meta.invest-gate.yaml` and `meta.spidr-gate.yaml` declare each Pass 3 check's `id` and `severity` in their `pass_3_rules` block; `_pass3_invest.py` and `_pass3_spidr.py` stamp that same `rule_id` on every `Issue` they emit and take their severity from the meta file. The drift test asserts three-way agreement: every declared rule is emitted by the code, every emitted rule is declared, and every declared rule is exercised by at least one fixture |
| BR-G10 | Generated authoring guide must be current with the schema | `docs/ROADMAP.md` Goal 15 | Yes — `tests/test_authoring_guide.py` | `docs/AUTHORING-GUIDE.generated.md` is derived from `nsm/meta.schema.yaml`, `meta.connection-types.yaml`, and `meta.story-taxonomy.yaml` by `tools/nsm_context.py guide`. The drift test regenerates the guide and fails when the committed copy differs. Regenerate with `python tools/nsm_context.py guide` |
| BR-G13 | The machine-checked enum registry must not drift from the vocabularies that define the terms | `docs/ROADMAP.md` Goal 15 | Yes — `tests/test_enum_registry_drift.py` | BR-S17 reads every vocabulary from `meta.schema.yaml` § `enum_values`. `story_type` and `scene_type` are defined in `meta.story-taxonomy.yaml`, `outcome_type` in `meta.domain-vocabulary.yaml`, and `assertion_type` is documented on the universe node. The test asserts each pair of sets is identical in both directions, so registering a new type in its defining file without mirroring it into `enum_values` fails the build |
| BR-G12 | A universe root that is declared but absent fails loudly — it never degrades to validating nothing | [ADR 0004](decisions/0004-universe-root-is-resolved-not-assumed.md) | Yes — `tests/test_universes_root_config.py`, `tests/test_pre_commit_hook.py` | A spec repo may declare `universes_root` in `.story-complete.toml` at its root (Chronium keeps `universe/`; the default stays `universes/`). When a root is declared and does not exist, or is declared outside the repo, the engine exits blocking; it never silently finds zero universes and reports success. The CLI and both hook templates share one resolution. The pre-commit hook gets its path prefix from `nsm-context root --relative-to` — a prefix it cannot get blocks the commit — and validates the universes a commit deletes from as well as those it adds to or changes |
| BR-G16 | A meta file that cannot be parsed is fatal — it is never treated as absent | `docs/ROADMAP.md` Goal 15 | Yes — `tests/test_meta_loader.py` | A meta file section that does not parse raises `MetaFileError` naming the file and the parse failure; it is never skipped. BR-S18 governs the content the engine validates, BR-G16 the registries it validates *against* |
| BR-G15 | A fixture validates the universe it declares, or it fails — it never silently validates a different node set | `docs/ROADMAP.md` Goal 15 | Yes — `tests/test_fixture_contract.py` | A fixture that declares a `universe_path` validates exactly that universe. A declared path that does not resolve fails when the engine's own `universes/` is present (the path is stale), and skips only when it is absent (the engine is installed without its corpus). It never falls back to scanning for a tag |
| BR-G17 | A BR ID is an identity — a duplicate is fatal, never a silent merge | [ADR 0007](decisions/0007-continuity-not-marionette.md) | Yes — `tests/test_br_id_uniqueness.py` | Each BR ID identifies exactly one rule. Two rows in the `## Category N` tables claiming one ID raise `DuplicateRuleIdError` naming the ID and every row that claims it, and the CLI renders it as a blocking failure. The Gap Summary may repeat IDs as cross-references |
| BR-G18 | The distributed plugin must not drift from the sources it is built from | `docs/ROADMAP.md` Goal 17 | Yes — `tests/test_plugin_build.py` | The Cowork plugin's skill body is the same content as `templates/cowork-project-instructions.md`. The plugin is built, never hand-maintained: `tools/build_plugin.py` assembles it, `--check` regenerates and diffs, and the test fails CI when the committed plugin does not match its sources. **This rule is expected to retire** when org-wide plugin distribution ships; delete it then rather than maintain it |
| BR-G21 | A scoping request the engine cannot honour is refused, never silently ignored | [ADR 0002](decisions/0002-absence-is-not-approval.md) | Yes — `tests/test_result_severity.py` | `--perspective X` against a universe that does not declare `scoped_overlay: true` exits 1 naming the universe and the missing declaration, and `validate_universe()` records `perspective_applied` in its result for callers that never see a CLI |
| BR-G20 | A gate that cannot read its own inputs fails closed — it never disarms itself on damage | [ADR 0002](decisions/0002-absence-is-not-approval.md) | Yes — `tests/test_check_rule_coverage.py` | `check_coverage` fails when the catalogue is present but yields zero rules. A catalogue file that is absent is the installed-engine case and is skipped by the caller |
| BR-G19 | A run that validated nothing is not a pass — the verdict states the scope it covered | [ADR 0002](decisions/0002-absence-is-not-approval.md) | Yes — `tests/test_universes_root_config.py`, `tests/test_fixture_contract.py` | If no universe yields any node, the run exits 2 naming the root it searched. A directory under the root that yields no nodes is named as a warning beside the universes that did validate. This holds for every entry point — all universes, `--universe X` and `--path X` — through one guard. `--test` counts skipped fixtures in its denominator and names them, and fails when the fixture count on disk differs from `fixture_count` in `nsm/test/CORPUS.yaml` |
| BR-G14 | An advisory never colours the result — a run whose only findings are informs is a pass | [ADR 0003](decisions/0003-inform-does-not-colour-the-result.md) | Yes — `tests/test_result_severity.py`, `test.inform-only-is-pass` | The validator emits three severities — `block`, `warn`, `inform`. An inform lands in its own bucket, prints as `[INFO]`, does not colour the result and never affects the exit code. Only `warn` yields WARN; only `block` yields FAIL |

---

## Category 11 — Continuity Conformance (planned)

Rules governing the spec-to-implementation conformance check — the Continuity triad
(Test, Architecture, and Experience Continuity). Layer taxonomy defined in
`docs/ARCHITECTURE.md` § The continuity layer taxonomy; build plan in `docs/ROADMAP.md` § 9;
self-model spec in `universes/story-complete/` (`object.test-continuity`,
`story.continuity-conformance`). A rule here stays GAP until its `test.continuity-*`
fixture exists. The severity column is itself a rule (BR-CT7): deterministic layers block,
the semantic layer warns.

**The fixtures are pytest fixtures, not `nsm/test/` universe fixtures.** An `nsm/test/`
fixture is a universe the validator runs a pass over; Continuity is not a pass. It is a tool
taking *two* inputs — a spec-side plan and an implementation-side manifest — and no single
universe directory can express a manifest.

**Continuity applies to the `product-spec` genre only.** The arm checks a spec against a
running implementation, so a genre with no implementation to check has nothing for it to
say. The gate is the genre profile (`meta.genre-profiles.yaml` § `check_override_keys` →
`continuity_applies`), not a universe-level opt-in field. A universe outside the genre is
refused by name rather than silently returning an empty result.

**Layers short-circuit.** A Layer 2 failure stops the run before Layer 3: matching
assertions against a manifest whose scene references do not resolve would report every
outcome of an unresolvable scene as unasserted, burying the one reference error that caused
it.

**The manifest `kind` vocabulary is `coverage_role`.** BR-CT4 needs to know which tests are
negative tests, and `coverage_role` already answers that on the spec side. One vocabulary,
one registry (`enum_values.coverage_role`), two enforcement points: Pass 1 checks node
headers (BR-S16), Layer 1 checks the manifest.

BR-CT3 reads the structured outcome format: every outcome carries a stable ID
(`{scene-id}/o{n}`, BR-S20) in the scene's `expected_outcomes[]` header array, and generated
tests carry the ID they cover.

| BR ID | Validator Rule | Source | Layer | Sev | Condition | Fixture | Status |
|---|---|---|---|---|---|---|---|
| BR-CT1 | manifest is extracted, not self-reported | `docs/ARCHITECTURE.md` § layer taxonomy; format spec `docs/CONTINUITY-MANIFEST.md` | 0 | block | A conformance run is requested against a manifest with no `provenance` block, a `provenance` that is not an object, or one missing any of `extractor`, `method`, `collected_at`. Rejected unread — no other layer runs | `test.continuity-unextracted-manifest` | ACTIVE |
| BR-CT2 | every active scene has a covering test | `docs/ROADMAP.md` § 9 | 2 | block | An active, non-stub scene in the spec graph has no test entry carrying its scene ID, or a manifest entry names a scene the plan does not contain | `test.continuity-uncovered-scene` | ACTIVE |
| BR-CT3 | every outcome maps to an assertion | structured outcome format spec (ROADMAP § 9) | 3 | block | An `expected_outcomes[]` entry's stable outcome ID appears in no test assertion. Every outcome is load-bearing ([ADR 0008](decisions/0008-every-outcome-is-load-bearing.md)) — there is no severity to exempt one | `test.continuity-unasserted-outcome` | ACTIVE |
| BR-CT4 | adversarial cases have negative tests | `docs/ROADMAP.md` § 9 | 3 | warn | A scene declaring `## When It Goes Wrong` cases has no covering test of `kind: adversarial` | `test.continuity-uncovered-adversarial` | ACTIVE |
| BR-CT5 | rules_in_effect NFR checks present | `docs/ROADMAP.md` § 9 | 3 | warn | A scene's `rules_in_effect` rule appears in no covering test's `nfr_checks[]` | `test.continuity-uncovered-nfr` | ACTIVE |
| BR-CT6 | stale eval_result is conformance unknown | `docs/ARCHITECTURE.md` § layer taxonomy | 3 | warn | The scene's latest `eval_result` records an outcome-block hash that no longer matches the scene — the conformance claim predates the current spec. Scope of the hash is `expected_outcomes` + `world_change` + `pass_threshold`, fixed permanently ([ADR 0006](decisions/0006-ratification-canonicalization.md); `meta.schema.yaml` § `outcome_block_canonicalization`) | `test.continuity-stale-eval` | ACTIVE |
| BR-CT8 | the declared pass_threshold is met | `docs/ARCHITECTURE.md` § layer taxonomy | 3 | block | A scene's covering tests were run and their pass rate is below the scene's declared `pass_threshold`. Fires only when the manifest carries a **non-empty** `results[]`; a collection-only manifest (no `results`, or `results: []`) is reported as such, never as passing. Also fires when results exist but none of a scene's covering tests has one — the threshold was never shown to be met. In a run with results, a scene with any outcome no result judged is listed in `conformance_unknown`, and `pass/fail` is dropped from `answered` while `conformance_unknown` is non-empty | `test.continuity-threshold-unmet` | ACTIVE |
| BR-CT7 | LLM findings never block | `docs/ARCHITECTURE.md` § severity policy | 4 | block (meta) | A Layer 4 (semantic) finding is emitted at blocking severity — the report generator itself violates the determinism boundary | `test.continuity-semantic-severity` | GAP |

---

## Gap Summary

Rules defined in authoritative sources where the validator check is not yet implemented or lacks a dedicated fixture:

| BR ID | Rule | Category | Blocking? | Path to Active |
|---|---|---|---|---|
| BR-S10 | character_state_after required with character_state | Schema | No (warn) | Pass 3 equivalent (BR-I14) is ACTIVE; Pass 1 check not yet implemented |
| BR-S11 | emotional vocabulary term valid | Schema | No (warn) | Pass 3 equivalent (BR-I16) is ACTIVE; Pass 1 check not yet implemented |
| BR-CT7 | LLM findings never block (Category 11) | Continuity | Yes (block, meta) | Planned capability, specced in the self-model (`object.test-continuity`, `story.continuity-conformance`) ahead of any code. It governs a semantic layer that is deferred indefinitely (`module.test-adequacy` is not registered). The rule stays GAP on purpose, as the standing guard that if a semantic layer ever ships, its findings can never block. `continuity_check.py` reports `semantic_layer: not-run` |

There are two kinds of gap. BR-S10 and BR-S11 are *implementation drift*: the rule is enforced elsewhere and a duplicate check is missing. BR-CT7 is *planned capability*: the rule is catalogued ahead of its implementation, and its severity states what it will do once built, not a defect that is live today. A blocking drift gap would mean the validator fails to enforce something it claims to enforce; none exists.

---

## Protected File Fence

The following files are authoritative sources for the rules above. A `PreToolUse` Claude Code hook (`.claude/hooks/protect_files.py`) blocks any `Write` or `Edit` call targeting these files without explicit per-call approval from the project owner. It also blocks a `Bash` or `PowerShell` command that names one of them and writes to it: a redirect into the file, or a write command anywhere in the line (`sed -i`, `tee`, `mv`, `cp`, `rm`, `Set-Content`, `write_text`, `git checkout`, ...). The shell check reads the command's text, so it can be wrong both ways: a command that `cd`s first and names only the bare filename passes, and copying a protected file *out* is blocked. The fence slows an unapproved edit down; git history and PR review are what catch one that gets past it.

```
nsm/meta.schema.yaml              — all schema rules, node types, integrity rules
nsm/meta.invest-gate.yaml         — INVEST gate specification
nsm/meta.spidr-gate.yaml          — SPIDR gate specification
nsm/meta.connection-types.yaml    — connection type semantics
nsm/meta.story-taxonomy.yaml      — story and scene type registry
nsm/meta.genre-profiles.yaml      — genre-level check overrides
nsm/meta.reasoning-modules.yaml   — reasoning module registry
nsm/meta.variable-injection.yaml  — variable injection rules
nsm/meta.domain-vocabulary.yaml   — canonical term definitions
nsm/meta.scalability-constraints.yaml — known risk registry
nsm/meta.emotion-vocabulary.yaml  — emotion vocabulary
docs/PRINCIPLES.md                — foundational governance decisions
docs/BUSINESS-RULES.md            — this file
.claude/hooks/protect_files.py    — this fence
.claude/hooks/validate_node.py    — the editor hook (the local validation tier)
```

To request a change to a protected file, state the specific rule you are modifying, the before and after condition, and the test fixture that will validate the change.
