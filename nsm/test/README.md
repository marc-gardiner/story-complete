# NSM Validator — Regression Test Corpus

The Narrative State Machine (NSM) validator checks universe files for structural correctness before they are merged. It works in these passes:

- **Pass 1** — Does each file have the required fields and valid values? (Schema conformance)
- **Pass 2** — Does every reference point to a file that actually exists? (Reference resolution)
- **Pass 3** — Does the story graph make sense as a whole? (Semantic checks — orphaned scenes, unresolved contradictions, coverage gaps, pacing)
- **Pass 4** — Do universe-level fixture assertions hold? (Universe `all_reference` and mutual-exclusion declarations)
- **Pass 4** — LLM-assisted reasoning checks (on-demand only; not covered by this corpus)

Passes 1–Pass 4 are deterministic and run in the standard pipeline. Each subdirectory in this folder is a self-contained fixture that tests exactly one validator property across Pass 1, 2, 3, or Pass 4.

---

## Running a fixture

```
python nsm/validate.py --test
```

This runs the full regression corpus: the validator reads every `.md` node file in each fixture directory, runs the declared passes, and compares the result against that fixture's `expected.yaml`. The suite passes only if every fixture matches its `expected.yaml` exactly.

Golden fixtures are exceptions — they point to full live universes via `universe_path` rather than containing inline files. Four golden fixtures exist: `test.golden-three-pigs` (serialized-drama), `test.golden-story-complete` (product-spec), `test.golden-requirements-conflict` (contract) and `test.golden-issue-triage` (maintenance-service).

A golden fixture must point at exactly one universe directory and must load that universe's `universe.` node (BR-G15). Prefer a direct `universe_path` over `tag_filter`: a universe node need not carry tags, so filtering by tag can silently drop it — and without the universe node there is no genre and no Pass 4 assertions, so the fixture reports a pass over checks that never ran. `tests/test_fixture_contract.py` enforces both properties.

---

## expected.yaml format

```yaml
id: test.fixture-name
description: "One sentence describing what property this fixture tests"
# schema_version is pinned once for the whole corpus in nsm/test/CORPUS.yaml.
# Declare it here only when this fixture deliberately asserts old-schema
# behaviour — the per-fixture value overrides the corpus pin.

# pass_1_result: pass | fail | warn
# pass_2_result: pass | fail | warn | skip
# pass_3_result: pass | fail | warn | skip
# skip = this pass is not meaningful for this fixture
pass_1_result: pass
pass_2_result: fail
pass_3_result: skip

failures:
  - node_id: scene.test-scene
    pass: 2
    field: primary_character
    severity: block
    reason: "referenced node character.nonexistent does not exist"

warnings:
  - node_id: story.active-story
    pass: 2
    field: connections.foreshadows[0]
    severity: warn
    reason: "referenced node story.future-story has status: stub"
```

---

## Fixture index

| Fixture | Pass | Property tested | Expected result |
|---|---|---|---|
| `test.golden-three-pigs` | 1–Pass 4 | Full valid universe — golden fixture for the `serialized-drama` genre. Zero warnings, zero blocks; its two SPIDR advisories do not colour the result (BR-G14). Pass 4 evaluates the universe's three `all_reference` assertions (BR-G15 — before the `universe_path` was corrected they never ran) | All pass |
| `test.inform-only-is-pass` | 3 | A universe whose only finding is the `test-fixture` role INFORM — guaranteed by construction, so no authoring choice can clear it. Asserts both halves of BR-G14: `pass_3_result: pass`, and the inform still emitted rather than suppressed | Pass 3 pass |
| `test.golden-story-complete` | 1–Pass 4 | Story Complete product spec universe — golden fixture for the `product-spec` genre; the product modelling itself | Pass with stubs/INVEST I warns |
| `test.golden-requirements-conflict` | 1–Pass 4 | Requirements-conflict universe — validates `contract` genre downgrades `contradicts_unresolved` to warning | Pass 3 warn |
| `test.schema-missing-required-field` | 1 | Scene missing its `location` field | Pass 1 block |
| `test.schema-wrong-id-prefix` | 1 | Character file whose `id` starts with `scene.` instead of `character.` | Pass 1 block |
| `test.duplicate-node-id` | 1 | Two scene files declaring the same `id` — both kept, the later one blocked naming both files (BR-S22) | Pass 1 block |
| `test.reference-shape-invalid` | 1 | A scene with a list-valued `location` and a scene with a list-valued `context_refs` — Pass 1 blocks on each naming the field, instead of a traceback (BR-S23) | Pass 1 block |
| `test.precondition-empty-outcome` | 1 | A scene's typed precondition (or a story's typed entry condition) writes `"outcome": null` or a blank — the key alone must not make it typed (BUG-33) | Pass 1 block |
| `test.schema-unknown-status` | 1 | Node whose `status` value is not in the allowed list | Pass 1 block |
| `test.character-missing-required-fields` | 1 | Character missing provenance fields (aliases, family_relationships, etc.) — BR-S14 | Pass 1 warn; Pass 3 warn (no story coverage) |
| `test.story-missing-required-fields` | 1 | Story missing structural fields (character, scenes) — BR-S15 | Pass 1 block |
| `test.story-entry-condition-unresolved` | 3 | A story's typed entry condition names a missing source, a stub source, or an outcome its source does not declare — BR-I23 (BUG-D05) | Pass 3 block |
| `test.broken-character-ref` | 2 | Scene that names a character file which does not exist | Pass 2 block |
| `test.broken-location-ref` | 2 | Scene that names a location file which does not exist | Pass 2 block |
| `test.stub-in-foreshadows` | 2 | A stub node is referenced in `foreshadows` — allowed with a warning | Pass 2 warn only |
| `test.stub-in-active-scenes` | 2 | A stub scene appears in the `scenes[]` list of an active story | Pass 2 block |
| `test.stub-in-draft-scenes` | 2 | A stub scene appears in the `scenes[]` list of a draft story — allowed with a warning | Pass 2 warn only |
| `test.stub-scene-broken-connection` | 2 | A stub scene declares `connections.follows_from` pointing at a node that does not exist — a stub scene's connections block is still checked, the same as every other stub node type | Pass 2 block |
| `test.circular-follows-from` | 3 | scene.a → scene.b → scene.a forms a loop — no story can traverse it | Pass 3 block |
| `test.circular-story-follows-from` | 3 | story.downstream → story.upstream → story.downstream forms a loop — neither story can come first | Pass 3 block |
| `test.orphaned-precondition` | 3 | A scene requires a world state that no earlier scene in the chain produces | Pass 3 block |
| `test.object-without-scene` | 3 | An object node exists but no scene exercises it | Pass 3 warn |
| `test.character-without-story` | 3 | A character node exists but appears in no story | Pass 3 warn |
| `test.rule-without-scene` | 3 | A rule node exists but no scene references it | Pass 3 warn |
| `test.unresolved-contradiction` | 3 | Two scenes are connected by `contradicts` and neither has been corrected | Pass 3 block |
| `test.schema-empty-required-field` | 1 | A scene's `primary_character`, `location` and `object` are present but `null` / `""` | Pass 1 block |
| `test.contradiction-empty-note` | 3 | The declaring scene's `resolution_note` is `""` — a key with no decision | Pass 3 block |
| `test.contradiction-one-sided-note` | 3 | Only the declaring scene has a note; the other endpoint has none | Pass 3 block |
| `test.contradiction-resolved` | 3 | Both endpoints carry a non-empty `resolution_note` | Pass 3 pass |
| `test.world-change-outcome-resolvable` | 3 | A typed precondition names an outcome that the source scene's `world_change` declares — should pass cleanly | All pass |
| `test.world-change-outcome-mismatch` | 3 | A typed precondition names an outcome that the source scene's `world_change` does not declare | Pass 3 block |
| `test.invest-i-dependent` | 3 | Story has a non-empty `follows_from[]` — INVEST I criterion (Independent) | Pass 3 warn |
| `test.invest-v-no-happy-path` | 3 | Story contains no happy-path scene — INVEST V criterion (Valuable) | Pass 3 warn |
| `test.invest-e-no-scenes` | 3 | Active story has an empty `scenes[]` list — INVEST E criterion (Estimable) | Pass 3 block |
| `test.invest-s-oversized` | 3 | Story has 8 scenes, exceeding the 7-scene limit — INVEST S criterion (Small) | Pass 3 warn |
| `test.invest-t-no-adversarial` | 3 | Story has no adversarial scene and no `contrasts_with` reference — INVEST T criterion (Testable) | Pass 3 warn |
| `test.invest-t-adversarial-via-retired-contrasts` | 3 | Story's only participating scene `contrasts_with` a `deprecated` scene carrying `coverage_role: adversarial` — a retired node cannot satisfy INVEST T | Pass 3 warn |
| `test.spidr-d-many-preconditions` | 3 | One scene has 4 preconditions (threshold is 3) — SPIDR D dimension; single dimension = inform only | Pass 3 warn |
| `test.spidr-story-soft-block` | 3 | Story triggers SPIDR D (4 preconditions) and R (3 rules_in_effect) — two dimensions means a soft block | Pass 3 warn |
| `test.spidr-story-hard-block` | 3 | Story triggers SPIDR I (depends_on), D (4 preconditions), and R (3 rules_in_effect) — three dimensions means a hard block | Pass 3 fail |
| `test.spidr-r-dimension-retired-rule` | 3 | Scene references a deprecated rule declaring `escalation_threshold` — a retired rule must not trigger the SPIDR R dimension | Pass 3 warn (INVEST T only) |
| `test.spidr-r-quantitative` | 3 | Scene references a rule declaring `escalation_threshold` — SPIDR R dimension (a measurable bound a first story can relax); single dimension = inform only | Pass 3 warn |
| `test.spidr-p-multiple-paths` | 3 | A scene leads to two scenes in the same story — a fork, SPIDR P (Paths) dimension; single dimension = inform only | Pass 3 warn |
| `test.spidr-p-retired-path` | 3 | A scene leads to two scenes in the story, one deprecated — a retired scene is not a path, so SPIDR P must not fire | Pass 2 warn (retired reference), Pass 3 warn (INVEST T only) |
| `test.spidr-i-dimension-retired-object` | 3 | A scene's object is deprecated and still declares `depends_on` — a retired object must not trigger the SPIDR I dimension | Pass 3 warn (INVEST T only) |
| `test.genre-check-override` | 3 | A genre override downgrades `contradicts_unresolved` from block to warning | Pass 3 warn |
| `test.as-of-milestone` | 1, 3 | `--as-of` milestone validation overrides future-milestone nodes to stub | Pass 1 warn, Pass 3 warn |
| `test.p4-all-reference-fail` | Pass 4 | Universe declares an `all_reference` assertion; a scene omits the required reference | Pass 4 block |
| `test.p4-mutual-exclusion-fail` | Pass 4 | A story contains two scenes declared mutually exclusive at the universe level | Pass 4 block |
| `test.p4-complete-cluster-fail` | Pass 4 | A scene in the subject set is missing a `contrasts_with` back-reference — `complete_cluster` assertion requires every subject to reference every other | Pass 4 block |
| `test.p4-field-ordered-fail` | Pass 4 | Two scenes declare `pass_threshold` values that are not strictly ascending — `field_ordered` assertion fails on the out-of-order node | Pass 4 block |
| `test.p4-field-unique-fail` | Pass 4 | Two scenes share the same `pass_threshold` value — `field_unique` assertion requires uniqueness across the subject set | Pass 4 block |
| `test.p4-outcome-absent-fail` | Pass 4 | A scene declares a `world_change` outcome that the `outcome_absent` assertion forbids | Pass 4 block |
| `test.p4-outcome-exists-fail` | Pass 4 | A scene has no `world_change` — the `outcome_exists` assertion requiring a named outcome blocks | Pass 4 block |
| `test.pass4-unresolved-subject` | Pass 4 | An assertion names a subject that is not a node — it can no longer be a silent no-op (BUG-A12) | Pass 4 block |
| `test.pass4-unknown-assertion-type` | 1 | An assertion declares an unregistered `type` (`outcome_exsits`) — the vocabulary is enforced at Pass 1 (BUG-A13) | Pass 1 block |
| `test.unresolved-variable` | 2 | Scene prose references a `{{scope.field}}` token the source node does not declare — variable injection | Pass 2 warn (not block) |
| `test.broken-connection-ref` | 2 | Scene `connections.follows_from` names a node that does not exist | Pass 2 block |
| `test.broken-story-character-ref` | 2 | Story `character` field references a character node that does not exist | Pass 2 block |
| `test.milestone-forward-coherence` | 3 | Scene in milestone v1.0 has a typed precondition sourcing from a scene in milestone v1.1 — source ships after consumer; also triggers boundary-report INFORMs | Pass 3 warn |
| `test.milestone-spelling-equivalence` | 3 | Scene in milestone `v1` sources from a scene in `v1.0` — the same milestone, so no forward-coherence warning and no boundary report (BUG-A08) | Pass 3 pass |
| `test.condition-no-satisfied-by` | 3 | A condition declares `satisfied_by: []` — no scene can ever produce its world state | Pass 3 block |
| `test.condition-satisfied-only-by-unauthored` | 3 | A condition's only `satisfied_by` scene is a stub — a non-empty list that no live scene backs is as unreachable as an empty one (BUG-A11) | Pass 3 block |
| `test.qus-conflict-candidate` | 3 | Two scenes declare `world_change[].sets` for the same world-state key with conflicting values and no `contradicts` edge between them | Pass 3 warn |
| `test.rule-invalid-enum` | 1 | Rule node declares `category: database` and `review_frequency: daily` — both are invalid enum values | Pass 1 block |
| `test.declared-enum-vocabulary` | 1 | Every field with a declared vocabulary is enforced (BR-S17). Scene carries `prominence: high` and two illegal `world_change[].outcome_type` values (`information-disclosed`, `state`); story carries an unregistered `story_type`. The legal outcome in the same scene must not be reported — the element-wise walk names the offending index | Pass 1 block |
| `test.scene-invalid-pass-threshold` | 1 | Scene declares `pass_threshold: 1.5` — outside the valid `[0.0, 1.0]` range | Pass 1 block |
| `test.scene-null-pass-threshold` | 1 | Scene declares `pass_threshold: null` — an explicit null is not the same as an absent field | Pass 1 block |
| `test.universe-invalid-genre` | 1 | Universe declares a `genre` value not registered in `meta.genre-profiles.yaml` | Pass 1 block |
| `test.cross-story-closed-entry` | 3 | A downstream story requires a condition that a prior story's `world_change` permanently closes — cross-story coherence block | Pass 3 block |
| `test.cross-story-unreachable` | 3 | A story has sourced entry conditions but no predecessor story in the graph that produces them | Pass 3 warn |
| `test.cross-story-episodic-suppress` | 3 | An `episodic-comedy` genre universe suppresses cross-story coherence checks — same structure that would block in `continuous` passes cleanly | All pass |
| `test.object-dependency-exempt` | 3 | An object appears only in another object's `depends_on` and has no scenes — dependency objects are exempt from the scene coverage check | All pass |
| `test.object-outcomes-precondition-pass` | 3 | A typed precondition resolves via `object.outcomes{}` (not `world_change`) — the named outcome exists | All pass |
| `test.object-outcomes-precondition-fail` | 3 | A typed precondition names an outcome absent from `object.outcomes{}` — resolution fails via the object path | Pass 3 block |
| `test.greimas-undeclared-actant-role` | 3 | Rule declares `actant_roles` for one story only; a scene in a different story references the rule — the second story is absent from `actant_roles` | Pass 3 warn |
| `test.greimas-opponent-no-mitigation` | 3 | Rule plays `Opponent` in a story via `actant_roles` but declares no `mitigation` field | Pass 3 warn |
| `test.signal-reaction-asymmetry` | 3 | Story contains a `signal` world_change outcome but no scene in the story declares an `explanation` outcome | Pass 3 warn |
| `test.genette-focalization-violation` | 3 | Scene precondition references an object outcome absent from that object's `exposes` list — character cannot observe it | Pass 3 warn |
| `test.propp-sequence-violation` | 3 | An onboarding story (spine position 1) declares `follows_from` a core-journey story (spine position 3) — predecessor has a higher Proppian ordinal, inverting the product arc | Pass 3 block |
| `test.propp-location-transition-violation` | 3 | A story's scene sequence visits an acquisition location (ordinal 3) then a departure location (ordinal 2) — the transition moves backward through the Proppian spine (narrative genres only) | Pass 3 warn |
| `test.propp-acquisition-outcome-required` | 3 | A core-journey story in a product-spec universe has no scene declaring `outcome_type: signal` in its `world_change` — the primary value delivery must produce a signal outcome | Pass 3 warn |
| `test.propp-acquisition-outcome-connections-scenes` | 3 | A core-journey story declares its scene list under `connections.scenes` (not top-level `scenes[]`) and its one scene does declare a signal outcome — B3b/B3c must resolve the scene list via `_get_story_scenes` and not false-positive | All pass |
| `test.decision-log-missing` | 3 | Story with `follows_from` and no `decision_log` — scope-narrowing dependency is undocumented. Inform-only, so the result is a pass (BR-G14); the fixture's inform assertions are what hold it to its purpose | Pass 3 pass |
| `test.spec-root-cause-chain` | 3 | `eval_result` with `result: fail` on a scene that has a `follows_from` ancestor — spec root-cause chain is surfaced as inform. The eval failed; the spec graph is clean, so Pass 3 passes (BR-G14) | Pass 3 pass |
| `test.deep-d-stub-at-top` | 3 | Arc whose first 2 stories have `status: stub` — arc shape cannot be assessed; `deep.p-no-ordering` also fires (no inter-arc ordering) | Pass 3 warn |
| `test.deep-e-unestimateable-arc` | 3 | Arc whose stories all lack `world_effects` — arc scope and completion cannot be estimated; `deep.p-no-ordering` also fires | Pass 3 warn |
| `test.deep-e-ignores-retired-world-effects` | 3 | Arc with one `deprecated` story carrying stale `world_effects` and one `active` story with none — the retired story's stale declaration must not mask DEEP-E on the live story | Pass 3 warn |
| `test.deep-p-no-ordering` | 3 | Arc whose constituent stories declare no `follows_from` ordering between each other — arc execution sequence is undefined; isolated single warning | Pass 3 warn |
| `test.telemetry-unregistered-event` | 3 | Scene `expected_outcomes[].telemetry.event` is absent from `meta.instrumentation-registry.yaml` — BR-T2; also emits the BR-T4 coverage inform | Pass 3 warn |
| `test.telemetry-unobservable-outcome` | 3 | A blocking `expected_outcomes[]` declares no telemetry binding — BR-T1 (unobservable); also emits the BR-T4 coverage inform | Pass 3 warn |
| `test.telemetry-success-criteria-unregistered` | 3 | Story `success_criteria[].event` (`measurement: telemetry`) is absent from the instrumentation registry — BR-T3; scene outcomes are prose-only so the warning is isolated | Pass 3 warn |

---

## Fixture file conventions

- Fixture node files use `"owned_by": "test-harness"` and `"tags": ["test-corpus"]`
- Prose sections contain `"Test fixture — not evaluated for prose quality."` as placeholder content
- Each fixture contains only the node files required to isolate the property under test — no extraneous nodes
- Node files that serve as valid support context (character, location, object) are prefixed `support.` in the filename to distinguish them from the node being tested

---

## Adding a new fixture

1. Create a subdirectory named `test.{property-being-tested}`
2. Add the minimum node files needed to isolate the property
3. Add `expected.yaml` declaring the expected result and all findings with exact field paths, split across three keys by severity: `failures:` (`block`), `warnings:` (`warn`), and `informs:` (`inform`). Each is compared as a multiset — an entry in the wrong bucket fails the fixture
4. Run the validator against the new fixture and confirm the output matches `expected.yaml`
5. Add the fixture to the index table above

Note on `informs:`. Informs do not colour the result (BR-G14), so a fixture whose only findings are informs declares `pass_3_result: pass`. That is precisely why they must still be asserted: the result no longer distinguishes a universe with advisories from one with none, so the `informs:` block is the only thing that would notice an inform silently ceasing to be emitted. Several are load-bearing — `test.golden-story-complete` pins the self-model maintenance reminder that CLAUDE.md requires to remain.
