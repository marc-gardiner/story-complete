# The Continuity Test Manifest — format spec

The manifest is the **implementation-side** input to a Continuity run. Its spec-side
counterpart is the test plan `tools/continuity_plan.py` emits. A conformance run is those
two documents matched against each other:

```
spec graph ──> continuity_plan.py ──> test plan  ─┐
                                                  ├─> continuity_check.py ──> report
implementation ──> extractor ──> manifest ────────┘
```

Story Complete never sees the consumer's code. **Extraction runs client-side**; only the
manifest crosses the boundary.

---

## The rule this format exists to serve

**BR-CT1 — the manifest is extracted, not self-reported.** A manifest with no
`provenance` block is rejected unread, before any other check runs.

This is Layer 0, and it exists because the rest of Continuity would otherwise validate a
*self-report*. The same harness that can override the spine can write a flattering
manifest. A manifest that conforms perfectly to this spec proves nothing about the code
unless it was mechanically derived from the code.

The block is deliberately weak, and it is worth being honest about how weak: **a
determined harness can fabricate it.** ADR 0006 says the same of the ratification hash.
What it catches is the real and recurring failure — a harness *summarising its own work*
instead of collecting it — which is a thing that happens by default, not by malice.

---

## Shape

```json
{
  "manifest_version": "1.0",
  "provenance": {
    "extractor": "story-complete-pytest@0.1.0",
    "method": "runner-collection",
    "collected_at": "2026-07-18T00:00:00Z",
    "commit": "abc123",
    "command": "pytest --collect-only -q"
  },
  "tests": [
    {
      "test_id": "tests/test_dashboard.py::test_first_data",
      "scene": "scene.first-data-arrives",
      "asserts": ["scene.first-data-arrives/o1", "scene.first-data-arrives/o2"],
      "kind": "happy-path",
      "nfr_checks": ["rule.no-personal-data"]
    }
  ],
  "results": [
    { "test_id": "tests/test_dashboard.py::test_first_data",
      "outcome": "pass", "duration_ms": 12 }
  ]
}
```

### `provenance` — required

| Field | Required | Meaning |
|---|---|---|
| `extractor` | yes | Name and version of the tool that produced this manifest. `name@version`. |
| `method` | yes | How the tests were found. One of `runner-collection`, `static-analysis`. |
| `collected_at` | yes | UTC ISO-8601 timestamp of the extraction run. |
| `commit` | no | VCS revision the implementation was at. Strongly recommended. |
| `command` | no | The exact command run. Strongly recommended — it is what makes the claim auditable by a human. |

A `provenance` block that is absent, is not an object, or is missing any required field
is a **Layer 0 block**. No other layer runs.

`method: static-analysis` is accepted but recorded as a weaker claim: it means the
extractor read the test source rather than asking the runner what it collected. Where a
stack has no collection API this is the honest fallback, and the report says which was
used rather than treating them as equivalent.

### `tests[]` — required

| Field | Required | Meaning |
|---|---|---|
| `test_id` | yes | Runner-native identifier, unique within the manifest. |
| `scene` | yes | The `scene.*` node ID this test covers. Resolved at Layer 2. |
| `asserts` | yes | Stable outcome IDs (`{scene-id}/o{n}`) this test asserts. May be empty; an empty list is a claim that the test asserts nothing traceable, which Layer 3 will hold it to. |
| `kind` | no | What kind of coverage this test provides. See below. |
| `nfr_checks` | no | `rule.*` node IDs this test checks. Consumed by BR-CT5. |

### `results[]` — optional

| Field | Required | Meaning |
|---|---|---|
| `test_id` | yes | Must match a `tests[].test_id`, and appear **at most once** in `results[]`. |
| `outcome` | yes | One of `pass`, `fail`, `skip`, `error`. |
| `duration_ms` | no | Wall-clock duration. |

**One result per test, or the manifest is refused.** `results[]` is joined to `tests[]` on
`test_id`, and the join takes the last entry for a repeated key. A retry-on-failure
harness emits exactly the shape that breaks it — `t1: fail` followed by `t1: pass` — and
the run then records a pass over a suite that failed. This is the same rule `tests[]`
already carries for the same reason: a duplicate does not make the join ambiguous, it
makes it silently wrong.

A manifest with **no results, or an empty `results[]`,** is a **collection-only**
manifest: it can answer "does the suite cover what the spec declares?" but not "does it
pass?". The report says which question it answered rather than reporting an unrun suite as
clean. The empty array is deliberately in that bucket — a suite that ran and collected
zero outcomes has judged nothing, so treating it as collection-only is the reading that
cannot overstate.

A manifest whose `results[]` covers **some** tests and not others is not collection-only,
but the report still will not claim more than it saw. A scene with any outcome that no
result judged is listed in `conformance_unknown`; a scene none of whose covering tests has
a result blocks under BR-CT8; and `answered` drops `pass/fail` while anything is unknown.

---

## The `kind` vocabulary — decided

`kind` reuses **`coverage_role`'s vocabulary**, read from
`meta.schema.yaml` § `enum_values.coverage_role`:

```
happy-path · adversarial · edge-case · discovery · decision
```

**Why reuse rather than define a manifest-side vocabulary.** `coverage_role` already
answers exactly the question BR-CT4 asks — *what kind of coverage is this?* — on the spec
side. A second vocabulary for the same axis would be a second statement of the same
distinction, and second statements drift (ADR 0005's whole subject). Matching a spec-side
`adversarial` scene against an implementation-side `negative` test would mean maintaining
a translation table forever, and a translation table is where the drift would live.

**Where it is enforced is different, and deliberately so.** `coverage_role` is enforced
at Pass 1 against node headers (BR-S16). `kind` is enforced at **Layer 1** against the
manifest, because a manifest is not a node and Pass 1 never sees one. One vocabulary, one
registry (`enum_values.coverage_role`), two enforcement points — each sitting where its
artifact actually gets read. The checker reads the registry rather than restating the
values, so adding a coverage role adds it here for free.

`kind` is optional. Absent, the test still counts for BR-CT2 (scene coverage) and BR-CT3
(outcome assertion); it just cannot satisfy BR-CT4, which needs to know a test is a
negative test. That is a report, not a defect: BR-CT4 warns.

---

## Writing an extractor

`tools/extract_pytest.py` is the reference implementation and the shape to copy. It is
~150 lines and it runs client-side.

The contract is two rules:

1. **Ask the runner, do not read the source.** `pytest --collect-only` reports what pytest
   will actually run — including parametrization and conditional skips — which is the
   difference between observed and described.
2. **Stamp your own provenance.** The extractor names itself in `provenance.extractor`.
   That is what makes the claim mean anything: the tool that did the collecting is the
   tool that signed for it.

Scene and outcome IDs come from the tests themselves — a marker, a docstring convention,
or a naming convention. The reference extractor reads a `@pytest.mark.scene(...)` marker
and falls back to parsing outcome IDs out of the docstring, because that is the
convention this repo's own suite already uses (`tests/test_continuity_plan.py` names the
outcome ID each test covers in its docstring).

An extractor that cannot determine a test's scene must **omit the test**, not guess. A
guessed mapping produces a green Layer 2 over a suite that does not cover what the report
claims — which is the failure this whole layer exists to prevent.

**A result carries the id the runner collected, and is never dropped in silence.** The
first rule applies to results as much as to tests. The reference extractor once rebuilt
each result's `test_id` from junit's dotted `classname`, so a test inside a class became
`tests/test_x/TestG.py::test_b`, a path that does not exist. It then filtered `results[]`
down to ids present in `tests[]`, and every class-based test's result disappeared from
every manifest it produced (BUG-A02). The `results[]` guard above would have refused
that manifest loudly, but the filter meant it never saw one. Now each junit case is
matched back to the node id `--collect-only` reported. The only results left out are
those for tests the extractor omitted because it could not tell their scene. A result
that matches nothing the runner collected stops extraction.
