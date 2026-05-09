# Deterministic Regression Test Corpus

Each subdirectory is a self-contained fixture that exercises exactly one validation property across Pass 1 (schema), Pass 2 (reference resolution), or Pass 3 (semantic graph). Pass 4 (LLM reasoning) is non-deterministic and is not covered here.

## Running a fixture

```
sdd validate test/constellations/test.broken-character-ref/
```

The validator reads every `.md` node file in the fixture directory, runs the declared passes, and compares the result against `expected.yaml`.

The golden fixture is an exception — it points to the canonical app/ constellation via `constellation_path` rather than containing inline files.

## expected.yaml format

```yaml
id: test.fixture-name
description: "One sentence describing what property this fixture tests"
schema_version: "1.2"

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

## Fixture index

| Fixture | Pass | Property tested | Expected result |
|---|---|---|---|
| `test.golden-three-pigs` | 1-3 | Full valid constellation (happy path) | All pass |
| `test.schema-missing-required-field` | 1 | Scene missing `location` field | Pass 1 block |
| `test.schema-wrong-id-prefix` | 1 | Character file with `scene.` id prefix | Pass 1 block |
| `test.schema-unknown-status` | 1 | Node with `status: "unknown-value"` | Pass 1 block |
| `test.broken-character-ref` | 2 | Scene references non-existent character | Pass 2 block |
| `test.broken-location-ref` | 2 | Scene references non-existent location | Pass 2 block |
| `test.stub-in-foreshadows` | 2 | Stub node referenced in `foreshadows` | Pass 2 warn only |
| `test.stub-in-active-scenes` | 2 | Stub scene in `scenes[]` of active story | Pass 2 block |
| `test.stub-in-draft-scenes` | 2 | Stub scene in `scenes[]` of draft story | Pass 2 warn only |
| `test.circular-follows-from` | 3 | scene.a → scene.b → scene.a cycle | Pass 3 block |
| `test.orphaned-precondition` | 3 | Precondition source scene not in story chain | Pass 3 block |
| `test.object-without-scene` | 3 | Object node with no scenes exercising it | Pass 3 warn |
| `test.character-without-story` | 3 | Character node appearing in no story | Pass 3 warn |
| `test.rule-without-scene` | 3 | Rule node not referenced by any scene | Pass 3 warn |
| `test.unresolved-contradiction` | 3 | Open `contradicts` edge between two scenes | Pass 3 block |
| `test.world-change-outcome-resolvable` | 3 | Typed precondition outcome found in source's `world_change` array | All pass |
| `test.world-change-outcome-mismatch` | 3 | Typed precondition outcome not in source's `world_change` array | Pass 3 block |
| `test.invest-i-dependent` | 3 | Story with non-empty `follows_from[]` — INVEST I criterion | Pass 3 warn |
| `test.invest-v-no-happy-path` | 3 | Story with no happy-path scene — INVEST V criterion | Pass 3 warn |
| `test.invest-e-no-scenes` | 3 | Active story with `scenes: []` — INVEST E criterion | Pass 3 block |
| `test.invest-s-oversized` | 3 | Story with 8 scenes (> 7 threshold) — INVEST S criterion | Pass 3 warn |
| `test.invest-t-no-adversarial` | 3 | Story with no adversarial scene or contrasts_with ref — INVEST T criterion | Pass 3 warn |
| `test.spidr-d-many-preconditions` | 3 | Scene with 4 preconditions (> 3 threshold) — SPIDR D dimension; 1 dimension = inform only | Pass 3 warn |
| `test.spidr-story-soft-block` | 3 | Scene triggers D (4 preconditions) + R (3 rules_in_effect) — 2 SPIDR dimensions → soft block | Pass 3 warn |
| `test.spidr-story-hard-block` | 3 | Object has depends_on (I) + 4 preconditions (D) + 3 rules_in_effect (R) — 3 SPIDR dimensions → hard block | Pass 3 fail |

## Fixture file conventions

- Fixture node files use `"owned_by": "test-harness"` and `"tags": ["test-corpus"]`
- Prose sections contain `"Test fixture — not evaluated for prose quality."` as placeholder content
- Each fixture contains only the node files required to isolate the property under test — no extraneous nodes
- Node files that serve as valid support context (character, location, object) are prefixed `support.` in the filename to distinguish them from the node being tested

## Adding a new fixture

1. Create a subdirectory named `test.{property-being-tested}`
2. Add the minimum node files needed to isolate the property
3. Add `expected.yaml` declaring the expected result and all failures/warnings with exact field paths
4. Run the validator against the new fixture and confirm the output matches `expected.yaml`
5. Add the fixture to the index table in this README
