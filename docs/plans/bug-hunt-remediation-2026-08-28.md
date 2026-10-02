# Bug-Hunt Remediation Plan — 2026-08-28 sweep

**Purpose.** A single, durable instruction file for a fix session. It assumes none of
the hunt conversation: each finding carries its own code anchors, a concrete failure
scenario, and fix instructions. Work top to bottom in § Fix order.

**Honesty note.** The charter was *whole repo, ranked fresh, ~25–35 findings*, with an
explicit ruling on the record that a count is a **ceiling on effort, not a quota**. This
sweep produced **28 findings** — 1 Critical, 5 High, 11 Medium, 4 Low, 7 Info/code-read.
Of those, **21 are verified by a committed failing test** (1 Critical, 5 High, 11 Medium,
4 Low) and **7 are code-read only**, listed separately and never mixed into the verified
count. **One of the 28 (BUG-A17) was already on the roadmap** and is kept only because
this sweep sharpens its failure mode from "a colleague is inconvenienced" to "their
commits pass the hook unvalidated" — see the note on it below, and the Phase 0 lesson it
carries.

The ceiling is where it is because the sweep was time-boxed to the surfaces where a
defect changes a *verdict*: the four validator passes, the node loader, the Continuity
Layer 0/3 boundary, the ratification hash, and the CI/hook gate. `_meta.py`, the
variable-injection resolver, `nsm_context.py`, and the visualisation tools were not read.
See § Areas not swept.

**One structural observation worth more than any single finding.** The 2026-07-21 sweep
named its own lesson: *a correct fix that lands on one branch and not its sibling*. That
lesson recurred inside the fix it produced. **BR-G19 — "a run that validated nothing is
not a pass" — was implemented on `_cli._main`'s all-universes branch and on neither of
its two siblings** (`--universe`, `--path`), and `action.yml` runs the `--universe` form
(BUG-A03). Beside it sit four more of the same shape: `resolution_note` is presence-tested
where `_is_typed_precondition` already taught that lesson (BUG-A04); duplicate keys are
guarded for outcome IDs and for `test_id` but not for the node ID itself (BUG-A05);
`_participation` owns the status predicate but four `_pass2` sites answer it differently
and the existing ratchet cannot see them (BUG-A10); and the pre-commit hook's own comment
describes the exact bug it still has on macOS (BUG-A17). § Ratchets is aimed at that class.

---

## How to run the repros

- Branch: `chore/bug-hunt-repro-tests-2026-08-28` (off `main`). Files:
  - `tests/test_bughunt_repro_2026_08_28.py` — the 21 repros (BUG-A01..BUG-A18, some
    parametrised)
  - `tests/bughunt_gate.py` — the env-var gate, reused unchanged from the last sweep
- The repros assert the **correct** behaviour, so they FAIL while the bug is unfixed.
  They are skipped unless `STORYCOMPLETE_BUGHUNT=1`, so the default suite stays green.

Verified both ways on 2026-08-28:

| Run | Result |
|---|---|
| `STORYCOMPLETE_BUGHUNT=1 python -m pytest tests/test_bughunt_repro_2026_08_28.py` | 26 failed — each read and confirmed to fail for its stated mechanism |
| `python -m pytest tests/ -q` | 725 passed, 26 skipped |
| `python nsm/validate.py --test` | 109/109 fixtures passed; BR coverage PASS |

```bash
# run the repros (they should fail)
STORYCOMPLETE_BUGHUNT=1 python -m pytest tests/test_bughunt_repro_2026_08_28.py -v

# one bug at a time
STORYCOMPLETE_BUGHUNT=1 python -m pytest tests/test_bughunt_repro_2026_08_28.py -k resolution_note -v

# the normal suite (repros skipped)
python -m pytest tests/ -q
python nsm/validate.py --test
```

PowerShell: `$env:STORYCOMPLETE_BUGHUNT = "1"` instead of the inline prefix.

**Per-fix workflow** (failing test → fix → green):

1. Run the bug's repro with the gate on; watch it fail.
2. Apply the fix below.
3. Watch it pass, then **delete the `@bughunt` decorator from that test** so it becomes
   a permanent regression test. That un-gating step is the entire reason the gate exists.
4. Run the neighbouring suites: `python -m pytest tests/ -q` **and**
   `python nsm/validate.py --test`. Read the runner's own summary line — do not trust
   `$?` through a pipeline.
5. Branch discipline: never commit to `main`. One fix branch per cluster, PR to merge.

**A note on the environment.** `nsm-validate` on `PATH` in this workspace resolves to a
**stale pip-installed copy** in `site-packages`, not the working tree — it lacks the
BR-G19 fix entirely. Two findings were initially mis-measured against it. Every repro
here runs the source tree explicitly (`PYTHONPATH` + `from nsm import _cli`). Do the same
when hand-checking, or `pip install -e .` first.

Decision-flagged items (⚑) change contract or product semantics — get a ruling before
implementing them. They are collected in § Decisions needed.

---

## CRITICAL

### BUG-A01 ⚑ · Continuity reports `pass` over evidence it never gathered

- **Where** `tools/continuity_check.py` — `_layer_3` (BR-CT8 block, ~line 226:
  `judged = [...]; if judged:`), `_outcome_result` (~line 141), and `check`'s
  `conformance_unknown` assembly (~line 300).
- **Failure** A plan with two active scenes. `scene.a` is covered by a module-level test
  that passed; `scene.b` is covered by a class-based test that **failed**, whose result
  was dropped upstream (BUG-A02). `check()` returns:
  `result: "pass"`, `answered: ["coverage", "pass/fail"]`, `findings: []`,
  `conformance_unknown: []`, and `outcome_results: {"scene.b": {"scene.b/o1": "unknown"}}`.
  A report that claims pass/fail authority, reports no unknowns, and says pass — over an
  outcome nothing judged and whose real verdict was *fail*.
- **Why it is Critical** This is the product's central promise inverted. The
  architecture's own words are *"proof, in this system, knows when it has expired"*, and
  BR-CT8's comment says *"an unrun suite reported as passing is BR-G12's failure through
  another door."* This is that door, opened by a partial run rather than an absent one —
  which is worse, because `collection_only` correctly flips to `True` when **every**
  result is missing (that path is honest) and stays `False` when only some are.
- **Repro** `test_conformance_never_claims_pass_over_unjudged_outcomes`
- **Fix** Three changes, all in `continuity_check.py`:
  1. In `check`, extend `unknown` to include any scene with at least one
     `outcome_results[scene][*] == "unknown"`, not only scenes with
     `layer_3_ready: False`. `unknown` already forces `result: "warn"`.
  2. In `_layer_3`, when `tests` is non-empty and `judged` is empty for a scene while the
     manifest is **not** `collection_only`, emit a finding rather than skipping BR-CT8 —
     "the suite ran and judged none of this scene's covering tests" is a defect, not an
     absence.
  3. Make `answered` per-scene-honest, or drop `"pass/fail"` from it whenever `unknown`
     is non-empty. A single top-level claim over a mixed run is the thing that misleads.
- **⚑** (3) changes the report contract that a consuming repo's gate reads. Report
  version is already `1.1`; this is a `1.2` unless (1) and (2) alone are judged enough.

---

## HIGH

### BUG-A02 · the extractor builds a `test_id` that can never join, then hides it

- **Where** `tools/extract_pytest.py` — `run_suite` (~line 158, the `classname` →
  `file_part` reconstruction) and `build_manifest` (~line 218,
  `manifest["results"] = [r for r in results if r["test_id"] in known]`).
- **Failure** A suite with one module-level test and one test inside a class.
  `collect()` returns `tests/test_demo.py::TestGrouped::test_in_a_class`; junit reports
  `classname="tests.test_demo.TestGrouped"`, which `run_suite` turns into
  `tests/test_demo/TestGrouped.py::test_in_a_class` — a path that does not exist.
  `build_manifest`'s filter then drops it. **Every class-based test's result is silently
  discarded from every manifest this extractor produces.**
- **The filter is the aggravating factor.** `continuity_manifest._check_results` already
  raises `ManifestError("results[0] reports on '…', which is not in tests[] — a result
  for a test the manifest does not declare cannot be joined")`. Verified: feeding the
  unfiltered result straight to `check()` raises loudly. `build_manifest`'s filter is
  what converts that guard into silence.
- **Repro** `test_extractor_results_join_class_based_tests`
- **Fix** Two parts, both needed:
  1. Stop reconstructing the id. Ask pytest for it: add `-o junit_family=xunit2` and read
     the `file` attribute, or (simpler and exact) map results back by running collection
     and junit in the same invocation. Minimum viable correction: split `classname` on
     `.`, treat the trailing segments that are `CapWords` as class names, and rebuild as
     `path/to/module.py::Class::name`. Cover a nested class and a parametrised id in the
     test.
  2. Delete the silent filter in `build_manifest`. If a result cannot be joined, that is
     a bug in the extractor and must surface — let `parse_manifest` reject it, which is
     what `main()` already calls it for ("never emit a manifest our own checker would
     refuse"). A drop-count logged to stderr is not sufficient; the manifest must not
     claim to have run a suite whose results it discarded.

### BUG-A03 · a named universe holding no nodes reports `Overall: PASS`, exit 0

- **Where** `nsm/_cli.py` — the `--path` branch (~line 407–420) and the `--universe`
  branch (~line 437–458). Both end `return 0 if _overall(result) != "fail" else 1` with
  no zero-node check. The correct guard exists only in the all-universes branch (~line
  490–505).
- **Failure** `mkdir -p repo/universes/hollow && cd repo && nsm-validate --universe
  hollow` → four green passes and `Overall: PASS`, exit 0. Same for
  `nsm-validate --path universes/hollow`. **`action.yml` runs exactly this command**
  whenever the `universe` input is set — the documented, recommended usage — so a spec
  repo whose named universe is empty (sparse checkout, bad merge, a renamed folder, a
  `.gitignore` that swallowed the tree) gets a *required status check that passes over
  zero nodes*.
- **This is BR-G19 unfinished.** Its catalogue entry already argues the case in its own
  words: *"never a green run over zero universes… A validator that silently checks
  nothing is worse than no validator, because it is trusted."*
- **Repro** `test_validating_an_empty_universe_is_not_a_pass[universe]` and `[path]`
- **Fix** Lift the guard into one helper both branches call — that is the point, not a
  second copy. Something like `_refuse_empty(nodes, label) -> Optional[int]` returning
  `2` with the BR-G19 stderr text when `not nodes`, used by all three branches. Exit `2`
  matches the all-universes branch and BR-G12's reservation of `2` for "the engine cannot
  answer". Update `docs/BUSINESS-RULES.md` BR-G19's condition column to name all three
  entry points, and add a fixture.

### BUG-A04 · an empty `resolution_note` clears a merge-blocking contradiction

- **Where** `nsm/_pass3_graph.py:106` —
  `if "resolution_note" not in node.header and override_contradicts:`
- **Failure** `scene.a` declares `connections.contradicts: ["scene.b"]` and
  `"resolution_note": ""` (or `null`, or `"   "`). Pass 3 reports **pass**; the block
  disappears. Verified: control case (no key) blocks; all three empty values clear it.
- **Why it is High** CLAUDE.md Rule #4 is non-negotiable and merge-blocking: *"Any scene
  with a `contradicts` connection is merge-blocked… The contradiction must be resolved
  — one scene corrected, or a design decision documented."* A key with no value documents
  no decision. This is the same presence-not-value shape as the known-open BUG-33
  (`_is_typed_precondition` testing only for key presence).
- **Repro** `test_empty_resolution_note_does_not_resolve_a_contradiction[""|None|"   "]`
- **Fix** Test the value, not the key:
  `if not str(node.header.get("resolution_note") or "").strip() and override_contradicts:`.
  The `"   "` parametrisation requires the `.strip()` — a whitespace-only note documents
  nothing. While here, decide the second half (⚑ below).
- **⚑** The self-model disagrees with the code about scope.
  `universes/story-complete/scenes/scene.contradiction-flagged.md:88` says Pass 3 *"checks
  whether **both endpoint scenes** have a documented resolution"*; the implementation
  checks only the declaring node's header. Either the code grows to check both endpoints
  or the self-model sentence is corrected. **Measured:** the whole corpus contains exactly
  **two** `contradicts` edges — `scene.completeness-req-conflict-flagged →
  scene.performance-req-approved` and `scene.freshness-breach-detected →
  scene.design-accepted`, both in `universes/requirements-conflict/`, both with no
  `resolution_note` by design, and both downgraded to warn by the `contract` genre. So
  **either ruling changes zero existing verdicts** — this is a free choice about which
  document is right, not a migration.

### BUG-A05 · a duplicate node `id` silently deletes a node from the corpus

- **Where** `nsm/_node_io.py:176` — `nodes[node.node_id] = node`, in `load_nodes`, with
  no collision guard.
- **Failure** Two files, `scene.first.md` and `scene.second.md`, both declaring
  `"id": "scene.dup"`. `load_nodes` returns 4 nodes where 5 files were written;
  `scene.first.md` is gone entirely — its `world_change`, its preconditions, its
  connections. `run_pass1` raises nothing. The most common way to produce this is
  copy-pasting a node file and editing the prose before the `id`.
- **Why it is High** The node ID is the primary key of the entire graph, and this is the
  one key in the system with no uniqueness guard. Pass 1 blocks on duplicate
  `expected_outcomes[].id` (BR-S20, *"a malformed or colliding key makes the join silently
  wrong"* — the identical argument); `continuity_manifest._check_tests` blocks on
  duplicate `test_id`. The graph's own key was never given the same treatment.
- **Repro** `test_duplicate_node_id_across_files_is_reported`
- **Fix** In `load_nodes`, detect the collision and keep both under distinguishable keys
  (filename-keyed, as broken nodes already are) so Pass 1 can block on them; or have
  `load_nodes` return the collisions and add a `_p1_check_duplicate_id` that blocks
  naming both paths. Blocking is right — two files claiming one identity is not a state
  any later pass can reason about. Add a `test.duplicate-node-id` fixture and a BR ID
  (nothing in the catalogue currently says the node ID is unique).

### BUG-A06 · a scene with null character/location/object passes Pass 1 and Pass 2

- **Where** `nsm/_pass1.py:139` (`_p1_check_required_fields`: `if rf not in h`) and
  `nsm/_pass2.py:134–139` (`_p2_check_scene_refs`: `if ref and ref not in nodes`).
- **Failure** A scene with `"primary_character": null, "location": null, "object": null`
  — or all three `""` — validates clean: `pass_1_result: warn` (only unrelated character
  warnings), `pass_2_result: pass`, and **no issue at all names the scene**. Pass 1's
  required-field check is satisfied by the key being present; Pass 2 skips a falsy ref
  before the existence check.
- **Why it is High** These three fields are the whole of what a scene *is* — who, where,
  what. A scene with all three empty also drops silently out of object coverage,
  character coverage, and Genette focalization, because each of those checks indexes on
  the field's value.
- **Repro** `test_scene_with_empty_required_reference_is_reported[None|""]`
- **Fix** Two edits, and both are needed — either alone leaves the hole open:
  1. `_p1_check_required_fields`: block when the key is absent **or** its value is empty
     (`h.get(rf) in (None, "", [], {})`). Word the two cases differently — "absent" and
     "present but empty" are different author mistakes.
  2. `_p2_check_scene_refs`: report an empty ref rather than skipping it. The same
     `if ref and ...` shape is in `_p2_check_story_refs` (`char_ref`) and
     `_p2_check_eval_result_refs` (`scene_id`) — fix all three, or this recurs on a
     sibling (see § Ratchets).
- **⚑ minor** (1) is a Pass 1 severity change and will move fixture expectations. Check
  the corpus first: `grep -l '": *null' universes/**/*.md`.

---

## MEDIUM

### BUG-A07 · an explicit JSON `null` in a list field crashes the validator

- **Where** 19 sites read a list-valued header field as `.get(key, [])` with no `or []`
  guard. Confirmed reachable and crashing: `nsm/_pass2.py:140` (`secondary_characters`),
  `nsm/_pass2.py:191` (`follows_from`, `leads_to`, `contrasts_with`, `contradicts`,
  `runs_parallel_to`), `nsm/_pass2.py:195` (`rules_in_effect`), `nsm/_pass2.py:200`
  (`foreshadows`), `nsm/_pass2.py:218/221` (object `scenes`, `rules`),
  `nsm/_node_io.py:172` (`tags`, when a `tag_filter` is passed),
  `nsm/_pass3_graph.py:54/104/629/632`, `nsm/_pass3_invest.py:62`,
  `nsm/_pass3_narrative.py:186`, `nsm/_pass3_node_state.py:103`,
  `nsm/_pass3_propp.py:70`, `nsm/_pass3_arc.py:98`, `nsm/_graph.py:65/69/73/77`.
- **Failure** A scene with `"connections": {"follows_from": null}`. Run
  `nsm-validate --path <dir>` and the CLI dies with an uncaught
  `TypeError: 'NoneType' object is not iterable` and a full traceback from
  `_pass2.py:191`. The exit code is 1, so the gate fails **closed** (that part is fine)
  — but the author is handed a stack trace instead of a finding, and nothing tells them
  which field or which node.
- **Repro** `test_null_list_field_is_a_finding_not_a_traceback[secondary_characters|
  follows_from|contradicts|foreshadows]`
- **Fix** The rest of the codebase already uses `or []` — `_get_preconditions`,
  `_get_rules_in_effect`, `_get_depends_on`, `_get_connections` all do. Two moves:
  1. Mechanically add `or []` at every site listed above.
  2. Better: add a Pass 1 type check so `"follows_from": null` is a *finding* rather than
     merely survivable. A list field declared with a non-list value is a schema error, and
     `meta.schema.yaml` already knows which fields are lists.
  Then add the ratchet in § Ratchets so site 20 cannot appear.

### BUG-A08 · `v1` and `v1.0` are not the same milestone

- **Where** `nsm/_header.py:112–125` — `_milestone_parts` / `_milestone_le`.
- **Failure** `_milestone_parts("v1")` is `[(0,1)]` and `_milestone_parts("v1.0")` is
  `[(0,1),(0,0)]`; a shorter list is strictly less than a longer one extending it. So
  `_milestone_le("v1.0", "v1")` is `False`. Two consequences, both verified:
  - `nsm-validate --as-of v1` rewrites every node milestoned `v1.0` to `status: stub` and
    strips its `world_change` — silently removing it from validation.
  - A scene at milestone `v1` whose typed precondition sources a scene at `v1.0` gets
    `"the source ships after the consumer — this precondition cannot be satisfied when v1
    delivers"`. Both scenes ship in the same milestone.
  `v1.0.0` vs `v1.0` has the identical shape.
- **Latent, not active — and the doc must say so.** **Measured:** **no node in any of the
  eight universes declares a `milestone` at all.** The only milestone values in the repo
  are `v1.0` and `v1.1` inside two fixtures (`test.milestone-forward-coherence`,
  `test.as-of-milestone`), and they happen to use consistent spellings, so nothing is
  mis-validating today. This is a real defect in a shipped, documented feature that no
  content has exercised yet — which is the cheapest possible moment to fix it, and the
  reason it is Medium rather than High.
- **Repro** `test_equivalent_milestone_spellings_compare_equal`
- **Fix** Right-pad the shorter part list with `(0, 0)` before comparing, so trailing
  zeros are insignificant. Do it in `_milestone_le` (and in `_milestone_parts`' consumers
  in `_p3_check_milestone_boundary_report`, which sorts by `_milestone_parts` directly).
  Fixing BUG-A09 in the same pass is natural — see below.

### BUG-A09 · a release candidate sorts *after* its own release

- **Where** same function. `_milestone_parts("v2.0-rc1")` is `[(0,2),(0,0),(1,'rc1')]`,
  which is greater than `[(0,2),(0,0)]` because the type-tagged tuple `(1, str)` sorts
  after any `(0, int)` and the longer list wins the prefix comparison.
- **Failure** `nsm-validate --as-of v2.0` stubs out every node milestoned `v2.0-rc1` —
  the release excludes its own release candidates. Verified: `scene.rc` at milestone
  `v2.0-rc1` becomes `status: stub` under `--as-of v2.0`.
- **Repro** `test_release_candidate_precedes_its_release`
- **Fix** Split on `-` separately from `.` and treat a trailing alphanumeric segment as a
  pre-release that sorts *before* the bare version, semver-style. If full semver is more
  than this deserves, the cheaper honest fix is to **reject** a milestone string the
  comparator cannot order confidently — a Pass 1 block naming the format — rather than
  ordering it wrongly in silence.
- **⚑ minor** Either fix defines the milestone format. Nothing in `meta.schema.yaml`
  currently constrains it; whichever way this goes, document it there.

### BUG-A10 · `status: null` silently disables BR-DP2, and the ratchet cannot see it

- **Where** `nsm/_pass2.py` lines 133, 224, 236, 263 — `status = h.get("status", "active")`
  — versus `nsm/_participation.py:89` — `node.header.get("status") or _ASSUMED_STATUS`.
- **Failure** An **active** scene referencing a **deprecated** character normally gets the
  BR-DP2 warn *"retirement is not complete until nothing active references it"*. Write
  the scene's status as an explicit `null` and the warn vanishes: `h.get("status",
  "active")` returns `None` (the key is present), `_p2_check_deprecated_ref`'s
  `if status != "active": return` fires, and the retirement burn-down list silently loses
  an entry. `node_status()` would have returned `"active"` for the same node.
- **Why it matters beyond the one warn** `_participation.py` exists because this question
  had five answers; this is a sixth, in the module that imports `_participation` for
  exactly this reason. And `tests/test_ratchets.py::test_only_participation_py_reads_a_
  nodes_status_field` is supposed to prevent it — its regex `_RAW_STATUS_READ` is anchored
  on the literal identifier `header`, and `_pass2` names its local `h`. **The ratchet has
  a rename-shaped hole.**
- **Repro** `test_explicit_null_status_still_reports_a_retired_reference`
- **Fix** Replace all four `_pass2` sites with `node_status(node)` from `_participation`
  (the function is already the single source of the `or "active"` rule), then widen
  `_RAW_STATUS_READ` so it matches the read regardless of the local's name — bind it to
  the `.get("status"...)` call shape and keep `_RAW_STATUS_ALLOWED` as the escape. Add
  `nsm/_pass2.py` to the allow-list only if a site genuinely needs the raw field.

### BUG-A11 · a condition satisfied only by unauthored scenes is not "unreachable"

- **Where** `nsm/_pass3_graph.py:748–760` — `_p3_check_condition_satisfiability` (BR-I13),
  which tests only `if not satisfied_by`.
- **Failure** `condition.k` declares `satisfied_by: ["scene.stub"]` where `scene.stub` has
  `status: stub`. Pass 3 reports **warn**, and the only thing said is the generic
  `scene.stub has status: stub — content not yet authored`. Nothing says the condition is
  unreachable. With `satisfied_by: []` — semantically the identical claim, *no live scene
  produces this world state* — Pass 3 **blocks** with BR-I13. The `deprecated` variant
  gets a BR-DP2 warn, which is adjacent but is a different claim at a lower severity.
- **Why it matters** `_participation.py`'s docstring states the rule this violates:
  *"The exclusion is two-directional and that is the whole point. A non-participating node
  is not held to a check, and it does not satisfy one for anything still live. Getting
  only the first half is what made the BR-DP1 coverage bug silent."* BR-I13 gets only the
  first half.
- **Repro** `test_condition_satisfied_only_by_nonparticipating_scenes_is_unreachable
  [stub|deprecated]`
- **Fix** Filter `satisfied_by` through `participates()` before the emptiness test:
  block when no *participating* scene satisfies the condition, and say which non-live
  scenes were named so the author can see why. Needs the `graph` (or `nodes`) passed into
  the check — it currently receives only `conditions`; add it to the `PASS3_CHECKS` row.
  Update BR-I13's catalogue text and add a fixture.

### BUG-A12 · Pass 4 silently skips an assertion whose subject does not resolve

- **Where** `nsm/_pass4.py` — every assertion branch: lines ~59, 77, 96, 119, 138, 171
  (`if subj_node is None: continue` / `if subj_node is not None:`).
- **Failure** A universe node declares
  `{"id": "assert.typo", "type": "outcome_exists", "subject": "scene.typoed", "outcome":
  "whatever"}`. `scene.typoed` does not exist. Pass 4 reports **pass** and emits nothing.
  The identical assertion against a real scene correctly blocks. Pass 2 does not check
  universe `assertions[].subject`, so nothing anywhere notices.
- **Why it matters** This is verbatim the defect `tests/test_fixture_contract.py` was
  written for, one layer up: *"three declared assertions were dead: violating one
  deliberately still produced `pass_4_result: pass`."* That was fixed at the fixture level
  and left open at the assertion level. A universe assertion is a claim someone chose to
  make; a rename or a deletion turns it into a no-op with no signal.
- **Repro** `test_pass4_assertion_with_an_unresolvable_subject_is_reported`
- **Fix** Add a pre-pass in `run_pass_4`: for every assertion, resolve every `subject` /
  `subjects[]` / `nodes[]` entry and block on any that does not exist, before dispatching.
  One check, all assertion types, and it cannot drift per branch.

### BUG-A13 · Pass 4 silently ignores an unrecognised assertion `type`

- **Where** `nsm/_pass4.py` — the `if atype == ... elif ...` dispatch chain, which has no
  `else`.
- **Failure** An assertion declaring `"type": "outcome_exsits"` (a transposition of
  `outcome_exists`) matches no branch, is skipped, and Pass 4 reports **pass**. The author
  believes the assertion is enforced.
- **Why it matters** It is the same closure argument `_p1_check_declared_enums` already
  makes for the schema's vocabularies: *"a vocabulary declared in the schema is enforced
  because it is in the table, not because someone remembered to write a check for it…
  the checks that consume those fields skip values they do not recognise, so the universe
  reported clean while the field silently disabled the very check it was meant to feed."*
  Pass 4's `type` is such a vocabulary and is not in `enum_enforcement`.
- **Repro** `test_pass4_unrecognised_assertion_type_is_reported`
- **Fix** Preferred: register the assertion-type vocabulary in `meta.schema.yaml`
  `§ enum_values` + `§ enum_enforcement` so BR-S17 enforces it for free and the two
  cannot drift. Fallback: add a terminal `else` in `_pass4` blocking on an unknown type.
  Do the first — it is the pattern the codebase already chose.

### BUG-A14 ⚑ · moving text across the header fence leaves the signature valid

- **Where** `nsm/_canonical.py:96` — `body = norm[:m.start()] + norm[m.end():]`.
- **Failure** Two regions concatenated with no separator, so the boundary between
  "before the header" and "after the header" is not represented in the hash. Verified:
  `"\nAPPROVED BY LEGAL\n" + fence + "\nBody text\n"` and
  `fence + "\nAPPROVED BY LEGAL\n\nBody text\n"` produce the **identical**
  `content_hash` — `3679e903fb5c…`. A signed node's visible content can be rearranged
  across its own header and BR-S19 reports the signature still valid.
- **Why it matters** The docstring states the invariant this breaks: the preamble is
  hashed *"[because] the engine's parser accepts one, and a hash that ignored it would
  let an edit land in front of a signed header without rotting the signature."* Relocating
  content across the fence is exactly that edit, and it survives.
- **Repro** `test_moving_body_text_across_the_header_fence_rots_the_signature`
- **Fix** Put a separator between the two regions, the same way `" BODY "` separates
  header from body: `body = norm[:m.start()] + "\n PREFENCE \n" + norm[m.end():]`, or
  hash the two regions as separate labelled sections.
- **⚑ and it is now-or-never.** ADR 0006 fixes the canonical form permanently, so this
  becomes unfixable the moment the corpus of signatures is non-trivial. **Measured
  during the hunt:** across all 947 hashable nodes in this repo, **2 carry a `ratified`
  block and 3 carry a `sealed` block** — five signatures total, all in-repo, all
  re-signable with one `nsm-ratify` run. Chronium's corpus is not measurable from here
  and must be checked before the change lands; if it is comparably small, this is an easy
  yes. Precedent exists: BUG-14 in the last sweep made exactly this kind of correction
  under ADR 0006 § One correction, after an audit that returned zero affected nodes.

---

## LOW

### BUG-A15 · an empty `milestone` means two different things

- **Where** `nsm/_pass3_graph.py:531` — `if sm is None or _milestone_le(str(sm), m)` —
  versus `nsm/_pass3_graph.py:459` (`if not scene_milestone: continue`) and
  `nsm/_header.py:130` (`if milestone and not _milestone_le(...)`).
- **Failure** A scene declaring `"milestone": ""`. `_milestone_parts("")` is `[(1, "")]`,
  whose type tag `1` sorts after every numeric `(0, n)`, so `_milestone_le("", "v1")` is
  `False`. The milestone boundary report therefore excludes that scene's world changes
  from **every** milestone, while forward coherence (3.13) and `apply_milestone_filter`
  both treat an empty milestone as evergreen — available everywhere.
- **Repro** `test_empty_milestone_is_evergreen_everywhere`
- **Fix** Change line 531's gate from `sm is None` to falsy (`if not sm or ...`), matching
  its two siblings. Fold into the BUG-A08/A09 milestone pass.

### BUG-A16 · the pre-commit hook is blind to deletions

- **Where** `templates/spec-repo/pre-commit` — `git diff --cached --name-only
  --diff-filter=ACM`.
- **Failure** `git rm universes/demo/scenes/scene.a.md && git commit`. `--diff-filter=ACM`
  excludes `D`, so the pipeline yields nothing, `$universes` is empty, and the hook
  `exit 0`s having validated nothing. Verified in a scratch repo: `ACM` returns zero
  paths for a delete-only commit; `ACMD` returns the deleted file. Deleting a scene that
  other nodes reference is precisely what breaks the graph, and it is the one change
  shape the hook cannot see.
- **Repro** `test_pre_commit_hook_sees_deleted_nodes`
- **Fix** `--diff-filter=ACMRD` (rename and delete both matter). The universe name is
  still derivable from the deleted path, so the rest of the pipeline is unchanged.
  Check `templates/spec-repo/README.md` and any PostToolUse hook template for the same
  filter.

### BUG-A17 · the hook's root resolution silently falls back on macOS

> **Already logged — not a new find.** `docs/ROADMAP.md` § Repository Health carries this
> as an open item: *"`templates/spec-repo/pre-commit` uses `realpath --relative-to`, which
> is GNU coreutils… a colleague on macOS with BSD `realpath` would hit it."* I missed it in
> Phase 0 by reading `CLAUDE.md` and the prior bug-hunt document but **not** `ROADMAP.md`;
> the next hunt's Phase 0 must include it. What this sweep adds is the *failure mode*,
> which the roadmap entry understates: the consequence is not that a macOS colleague is
> inconvenienced, it is that their commits **pass the hook without being validated**. The
> entry should be re-worded to say so, and the repro below pins it either way.

- **Where** `templates/spec-repo/pre-commit` —
  `prefix="$(realpath --relative-to="$repo_root" "$universes_root" 2>/dev/null || echo "universes")"`
- **Failure** `realpath --relative-to=` is GNU coreutils. BSD `realpath` (stock macOS)
  does not have it, so the command fails, the `|| echo "universes"` fallback fires, and
  the hook filters staged paths against the hardcoded default prefix. In a repo declaring
  `universes_root = "universe"` in `.story-complete.toml`, `grep -E "^universes/…"`
  matches nothing, `$universes` is empty, and the hook exits 0.
- **Why it is worth filing despite being LOW-severity** It is verbatim the defect the
  comment three lines above it says was fixed: *"This used to filter staged paths against
  a hardcoded `^universes/` prefix. A repo that declares its own root… matched nothing,
  so the hook found no universes to check and exited green. A commit that was never
  validated, that reports as validated, is worse than no hook at all."* The fix was
  correct and is platform-conditional.
- **Repro** `test_pre_commit_root_prefix_has_no_silent_platform_fallback`
- **Fix** Two options. Portable shell — derive the prefix with parameter expansion
  (`prefix="${universes_root#"$repo_root"/}"`), which needs no `realpath` at all. Or
  better, have `nsm-context root` grow a `--relative` flag so the engine answers this too,
  consistent with the BR-G12 principle the hook's own comment invokes. Either way, the
  fallback must **fail loudly** rather than substituting a guess: a prefix the hook could
  not compute is the unresolvable-root case, and BR-G12 says that exits blocking.

### BUG-A18 · the fixture corpus can shrink in silence

- **Where** `nsm/validate.py:398–400` — `run_test_mode` discovers fixtures by globbing
  `TEST_DIR` for directories containing `expected.yaml`, and `_fixture_summary` reports
  `{passed}/{total}` over whatever it found.
- **Failure** Delete a fixture directory, or rename its `expected.yaml` to `expected.yml`,
  and it silently leaves the corpus. `--test` reports `108/108 fixtures passed. All
  fixtures passed.` and exits 0, and CLAUDE.md's pre-PR gate reads "all fixtures must
  pass". Partially mitigated: `check_rule_coverage` fails if a deleted fixture was the
  *sole* coverage of a machine-enforced BR ID — but not if the rule is covered elsewhere
  (98 rules are covered by 171 references across 113 IDs, so most have slack).
- **Why it belongs in the list** It is the same "verdict must state the scope it covered"
  rule BR-G19 already carries, applied to the one corpus the pre-PR gate rests on.
- **Repro** `test_fixture_corpus_size_is_pinned`
- **Fix** Add `fixture_count: 109` to `nsm/test/CORPUS.yaml` beside the existing
  `schema_version` pin — one file, already the corpus manifest, already the pattern — and
  have `run_test_mode` fail loudly when the count on disk differs. The repro asserts
  exactly that shape.

---

## Code-read findings (NOT verified by a failing test)

Each is a reading of the code, not a run. A fixer should write the suggested test as the
first step of the fix and confirm the defect before changing anything.

1. **`_load_marked_tests` does not resolve markers the way pytest does.**
   `tools/extract_pytest.py:112–140` imports each test module with
   `importlib.util.spec_from_file_location` + `exec_module` and reads
   `getattr(func, "pytestmark", [])`. That is not pytest's collection: no conftest, no
   plugins, no fixture machinery, and no merging of module-level `pytestmark` or
   class-level marks onto the function. The module docstring claims markers are "resolved
   the way pytest resolves them" and rule 1 of the file's own contract is *"ask the
   runner; do not read the source."* This branch does neither. It also **executes
   arbitrary consumer code at import time** outside pytest's sandbox.
   *Suggested test:* a fixture module with `pytestmark = [pytest.mark.scene("scene.x")]`
   at module level and a `@pytest.mark.scene(...)` on a class; assert both appear in the
   manifest.
2. **`run_suite` discards pytest's exit code.** `tools/extract_pytest.py:158` calls
   `_run(...)` and ignores the return value; if the junit file is absent it returns `[]`.
   A usage error (exit 4) or an internal crash (exit 3) becomes "no results", which
   `build_manifest` renders as `collection_only: True`. Honest-ish by accident, but a run
   that could not start should say so.
   *Suggested test:* invoke with a bogus pytest arg; assert it raises rather than
   returning `[]`.
3. **`_p3_check_spec_root_cause._trace_backwards` follows `predecessors[0]` only.**
   `nsm/_pass3_graph.py:363`. A scene with two `follows_from` predecessors gets a
   root-cause chain through whichever happens to be first in the JSON list — an arbitrary
   member of a set. INFORM-severity output, so the blast radius is a misleading message.
   *Suggested test:* two predecessors, assert the emitted chain is deterministic and
   either names both or states that it picked one.
4. **`_p3_check_circular_follows_from` recurses without a depth bound.**
   `nsm/_pass3_graph.py:60–88`. `find_cycle` is plain recursion; a `follows_from` chain
   deeper than Python's ~1000-frame limit raises `RecursionError` and kills the run.
   Unlikely at current corpus sizes (Curse of Strahd is the largest and nowhere near),
   which is why it is code-read rather than filed as a bug.
   *Suggested test:* generate a 1,500-scene linear chain; assert a verdict, not a crash.
5. **The QUS conflict check compares `str(value)`.** `nsm/_pass3_graph.py:604`. Scene A
   with `sets: {"door-open": true}` and scene B with `sets: {"door-open": "true"}`
   stringify to `"True"` and `"true"` and are reported as a conflict. Warn-severity false
   positive.
   *Suggested test:* the pair above; assert no conflict warn.
6. **`tools/serialize.py:95` re-implements `_is_typed_precondition` inline.**
   `isinstance(p, dict) and "source" in p and "outcome" in p` is a hand copy of
   `nsm._header._is_typed_precondition`. The two agree **today**, so this is not a live
   bug — it is the exact transcription shape that produced BUG-07 and BUG-08 in the last
   sweep, sitting in the same file those bugs were in. See § Ratchets.
7. **No mutation or coverage tooling exists.** `requirements-dev.txt` is
   `pytest>=8.0` + `pip-audit>=2.7`. There is no coverage plugin, no property-testing
   library, and no mutation tester, so neither Phase 1.5 aiming tool was available to
   this hunt — targeting was done by hand from test-file gaps. An **infrastructure
   finding, not a code defect**: add `pytest-cov` and `hypothesis` to `requirements-dev`,
   and run a scoped `mutmut` pass over `nsm/_pass3_*.py` and `tools/continuity_*.py` to
   aim the next sweep. `hypothesis` in particular would have found BUG-A08/A09 as a class
   rather than as two instances.

---

## Ratchets — stop the class, not the instance

Five of this sweep's findings are one shape: **a rule stated in one place and transcribed
into others, where the copies drift because nothing compares them.** Put the BUG id in
each rule's failure message so the next hunt inherits the analysis.

| Ratchet | Guards | Shape |
|---|---|---|
| No module reads a list header field as `.get(k, [])` without `or []` | BUG-A07 | AST or regex sweep over `nsm/` + `tools/` for `.get(<str>, [])` not followed by `or []`; allow-list the sites that are provably dicts. 19 offenders today. |
| Widen `_RAW_STATUS_READ` so it is not defeated by a rename | BUG-A10 | `tests/test_ratchets.py`'s regex anchors on the identifier `header`; `_pass2` names its local `h` and slipped through. Anchor on the `.get("status"` call shape instead. |
| `_is_typed_precondition` has exactly one definition | BUG-A02-adjacent, code-read 6 | Assert no module outside `nsm/_header.py` contains the literal `"source" in` … `"outcome" in` pair; assert `tools/serialize.py` imports the shared predicate. Mirrors the existing `normalize_outcome_id` ratchet exactly. |
| Every entry point that produces a verdict refuses a zero-node scope | BUG-A03 | Parametrise a test over all three `_cli._main` branches (`--universe`, `--path`, no-flag) against an empty directory; all three must exit non-zero. This is the ratchet the last sweep's lesson called for and did not get. |
| Presence-not-value: no gate is cleared by a key alone | BUG-A04, BUG-A06, and open BUG-33 | Sweep for `"<field>" in <header-ish>` used as a *pass* condition. Harder to automate than the others; at minimum pin the three known sites with explicit tests so a regression is loud. |

---

## Fix order

Ranked by dependency and payoff, not by severity alone.

1. **BUG-A02 then BUG-A01.** A02 is A01's cause. Fix the extractor's join and delete its
   silent filter first; then close A01's reporting hole so a *future* dropped result can
   never read as a pass either. Doing A01 alone leaves the data loss; doing A02 alone
   leaves the report willing to claim pass over unknowns.
2. **BUG-A03.** One helper, three call sites, and it is the finding most likely to be
   live in someone's CI right now. Ship it on its own branch.
3. **BUG-A04 and BUG-A06 together.** Both are presence-not-value on a gate; fixing them
   in one pass makes the § Ratchets entry writable while the reasoning is loaded.
4. **BUG-A07.** Mechanical and wide. Do it after A06 so the Pass 1/Pass 2 field-validation
   work is already in the diff, and land the ratchet in the same PR.
5. **BUG-A05.** Needs a new BR ID and a fixture; self-contained.
6. **BUG-A08, A09, A15 as one milestone pass.** One function, three defects, one set of
   tests. Settle the ⚑ format question first.
7. **BUG-A12 and BUG-A13 together.** Both are Pass 4 dispatch; one pre-pass and one enum
   registration.
8. **BUG-A11.** Needs a `PASS3_CHECKS` signature change and a BR text update.
9. **BUG-A16 and BUG-A17 together.** Both in one 60-line shell file.
10. **BUG-A18.** Two lines and a pin.
11. **BUG-A14 last, and only after the ⚑ ruling.** It is the one change that cannot be
    reversed cheaply.

**The docs-first sequence is not optional here.** BUG-A03, A04, A05, A06, A11, A12, A13
and A18 are all validator-behaviour changes and must follow CLAUDE.md § Development
Workflow: `docs/BUSINESS-RULES.md` → `universes/story-complete/` self-model →
`nsm/meta.*.yaml` → `nsm/test/` fixture → implementation. BUG-A05 and BUG-A13 need **new**
BR IDs (nothing in the catalogue says the node ID is unique, or that an assertion type
must be registered). BUG-A04's ⚑ is itself a self-model correction.

**Self-model currency.** BUG-A01, A02, A03, A05, A11, A12 and A13 all change what a tool
does or what a pass reports. Inspect `universes/story-complete/` for each and run
`python nsm/validate.py --universe story-complete` before and after — CLAUDE.md makes this
non-deferrable. `scene.contradiction-flagged.md:88` is already known to be wrong (BUG-A04).

**Schema changes.** BUG-A09 (milestone format), BUG-A13 (assertion-type enum) and
possibly BUG-A07 (list-field type checking) touch `meta.schema.yaml`. Read the changelog
block at the top of that file first and bump the version once, not three times.

---

## Decisions needed (⚑)

Batched here so they can be ruled on in one sitting. Each carries the measurement that
decides it, taken during the hunt.

1. **BUG-A01 — does the conformance report's `answered` field become per-scene?**
   Making `result` non-pass over unjudged outcomes is uncontroversial. Changing `answered`
   from a run-level claim to a per-scene one changes the report contract a consuming
   repo's gate reads (currently report version `1.1`). Options: (a) keep `answered` and
   rely on `conformance_unknown` + a warn result — smallest change; (b) drop `"pass/fail"`
   from `answered` whenever anything is unknown — honest, one-line, no schema growth;
   (c) go per-scene — most precise, a `1.2`. **Recommendation: (b)**, with (a)'s
   `conformance_unknown` fix landing regardless.
   **Ruled 2026-09-24: (b).** Implement fixes 1 and 2 in § BUG-A01, and drop
   `"pass/fail"` from `answered` whenever `conformance_unknown` is non-empty. No
   per-scene `answered`, no report version 1.2.

2. **BUG-A04 — does a `contradicts` resolution require a note on both endpoints?**
   The self-model says both; the code checks one. **Measured:** across all eight
   universes, the only `contradicts` edges lacking a `resolution_note` are the four
   deliberate ones in `universes/requirements-conflict/`, which the `contract` genre
   downgrades to warn by design. So **either ruling changes zero existing verdicts** —
   this is a free choice about which document is right, not a migration.
   **Ruled 2026-09-24: both scenes.** A `contradicts` edge is cleared only when *both*
   endpoint scenes carry a non-empty (after `.strip()`) `resolution_note`. The self-model
   sentence at `scene.contradiction-flagged.md:88` is right; the code grows to match it.

3. **BUG-A14 — fix the canonicalization fence boundary, given ADR 0006's permanence?**
   **Measured:** of 947 hashable nodes in this repo, **2 carry `ratified` and 3 carry
   `sealed`** — five signatures, all in-repo, all re-signable in one `nsm-ratify` run.
   The only unmeasured corpus is Chronium's, which must be counted before the change
   lands. If that count is comparably small this is an easy yes, and there is precedent:
   BUG-14 last sweep made exactly this kind of correction under ADR 0006 § One correction
   after an audit returning zero affected nodes. **Recommendation: fix it now** — the
   window closes as signature adoption grows, and the defect is in the trust anchor.
   **Ruled 2026-09-24: parked.** The ruling went one level up: ratification is not
   earning its place next to source control, so it was disabled (BR-S19 DISABLED, schema
   v1.20) rather than repaired. With no signature being checked, adoption cannot grow and
   the window this recommendation rested on no longer closes. A14 becomes a precondition
   of ever re-enabling ratification. The repro stays gated. Residual: `sealed` (BR-S21,
   still ACTIVE) shares the hash, so a pure move of existing text across an
   eval_result's header fence would not break its seal.

4. **BUG-A09 — what is a legal milestone string?** Nothing in `meta.schema.yaml`
   constrains the format, which is why the comparator is guessing. Either define it
   (semver-ish, with pre-release ordering) and implement the comparator to match, or
   constrain it narrowly (`vN.N` only) and **block** at Pass 1 on anything else. The
   second is less code and removes a whole class of silent mis-ordering. **Measured:**
   **zero nodes across the eight universes declare a `milestone`**; the only values in
   the repo are `v1.0` and `v1.1` in two fixtures. Either ruling is a no-op for existing
   content, and this is the cheapest moment the decision will ever be — the constraint
   costs nothing now and costs a migration once a universe adopts milestones.

5. **BUG-A06 — is "present but empty" a block or a warn at Pass 1?** Blocking is right
   for a scene's `primary_character` / `location` / `object`, but the required-field check
   is generic across node types and a blanket change will move fixture expectations.
   Recommendation: block, and audit first with `grep -l '": *null' universes/**/*.md`.
   **Ruled 2026-09-24: block.** The spirit of a required field is a concrete value, so
   "present but empty" (`null`, `""`, `[]`, `{}`) blocks at Pass 1, worded differently from
   "absent". Measured 2026-09-24: no scene in any universe has a null or empty
   `primary_character`, `location` or `object`. The generic required-field change still
   needs its corpus check across the other node types before landing.

---

## Areas not swept (honest gaps — a third hunt would start here)

> **Phase 0 lesson for the next hunt:** read `docs/ROADMAP.md` § Repository Health as
> chartering input, alongside `CLAUDE.md` and the prior plan documents. This sweep did not,
> and re-filed a known open item as a find (BUG-A17). The standing open-item lists are
> where a maintainer records "known, unfixed" — re-filing from them costs trust in the
> whole report.

- **`nsm/_meta.py` (441 lines)** — the meta-file loader, enum registry, and gate-severity
  resolution. Not read. It decides what severity every gate-driven check emits, so a
  defect here silently changes verdicts across every pass. `tests/test_meta_loader.py`
  and `tests/test_enum_registry_drift.py` exist and were not reviewed. **This is the
  highest-value target for the next sweep** — it is now what `_pass3_*` was to the last one.
- **`nsm/_variables.py` and variable injection** — flagged as unswept by the 2026-07-21
  hunt and *still* unswept. `_resolve_var_path`'s list-indexing and ID-chaining branches
  were named then as "the shape that hides an off-by-one or a type confusion". Two hunts
  have now walked past it.
- **`tools/nsm_context.py` (986 lines)** — the largest file in the repo, and the authoring
  export an agent reads. Only its status-read sites were checked (via the ratchet sweep).
  Its `guide` mode, slicing, and markdown assembly were not read.
- **`nsm/_pass3_invest.py`, `_spidr.py`, `_propp.py`, `_narrative.py`, `_telemetry.py`,
  `_arc.py`, `_node_state.py`, `_universe_role.py`** — read only for the specific shapes
  the class sweeps targeted (`.get(k, [])`, raw status reads, presence tests), never for
  what each check does or fails to catch. `_pass3_graph.py` was read in full and yielded
  five findings; the hit rate suggests the rest are worth the same treatment.
- **`nsm/_rename.py` (449 lines), `_ratify.py`, `_root.py`** — the remaining write and
  path-resolution paths. `_node_write.py` and `_canonical.py` were read (A14 came from the
  latter); these three were not. `_rename.py` is the largest write path in the repo.
- **`tools/eval_writer.py`, `backfill_outcome_ids.py`, `continuity_plan.py`** — read only
  where `continuity_check` reaches into them. `eval_writer` produces immutable run records,
  which makes a defect there permanent by construction.
- **`tools/visualize.py`, `visualize_radial.py`, `mermaid_graph.py`, `_slices.py`** —
  read-only output, low blast radius, deliberately deprioritised again. Checked only for
  the `follows_from`/`leads_to` normalisation that produced BUG-02 last time; that looks
  correctly handled now.
- **`tools/build_plugin.py`, `plugin/`, `scripts/audit_decision_points.py`,
  `scripts/derive_path_affects.py`** — the distribution and analysis surface. `scripts/`
  has no test file at all.
- **Mutation testing and coverage** — not run, because neither tool is installed and
  neither is in `requirements-dev.txt`. See code-read finding 7.
- **Property-based testing** — not available (`hypothesis` absent). BUG-A08 and BUG-A09
  are exactly the class a property test over generated milestone strings would have found
  as one finding instead of two, plus whatever else the generator turned up.
- **Concurrency, money, tenancy, time zones** — no surface here, same as last sweep. No
  currency, no scheduler, no shared mutable state, single-process CLI. Deliberately
  skipped, not overlooked.

---

## Known-not-bugs (do NOT re-file)

- **`contradicts` blocking only the declaring scene.** The issue names both scenes and the
  *universe* verdict fails, so both are merge-blocked through the gate. The scope question
  that IS live is the `resolution_note` one (BUG-A04 ⚑), not the block itself.
- **`build/lib/` holding stale copies of every module.** Untracked
  (`git ls-files build` returns nothing) and not importable in a normal run. Not a repo
  defect. The *installed* `nsm` in `site-packages` being stale is an environment issue,
  noted under § How to run the repros.
- **`nsm-validate` exiting 1 rather than 2 on the BUG-A07 traceback.** The gate fails
  closed, which is the correct direction. The defect is the missing diagnostic, not the
  exit code.
- **`collection_only` flipping True when *every* result is missing.** That path is honest
  — it correctly narrows `answered` to `["coverage"]`. Only the mixed case misreports
  (BUG-A01).
- **`_corpus_schema_pin`'s global cache using `is None`.** Correct — an empty pin caches
  as `""` and is not re-read.
- **`_run_fixture`'s multiset comparison of failures/warnings/informs.** Correct
  containment in both directions.
- **`_topo_sort_stories` double-counting `follows_from`/`leads_to`.** Investigated and
  rejected by the 2026-07-21 sweep; still self-cancelling.
- **`_get_story_scenes` falling through to `connections.scenes` on an empty top-level
  `scenes: []`.** Reachable but harmless — both spellings mean the same thing and the
  empty case produces the same result either way.
- **Pass 4 gating on Pass 2 rather than Pass 3.** Deliberate, documented at
  `validate.py:128-130`.
- **`_result_from_issues` not letting `inform` colour the result.** Ratified (ADR 0003,
  BR-G14).

---

## Bookkeeping for the fix session

- **Branch discipline:** repros are on `chore/bug-hunt-repro-tests-2026-08-28`. Never
  commit to `main`. Branch each fix cluster off that branch (or rebase it onto your fix
  branch) so the repros travel with the fixes; PR to merge, per the repo's git workflow.
- **Every fixed bug:** delete the `@bughunt` decorator from its test so it becomes a
  permanent regression test. That is the whole point of the gate.
- **Install editable first:** `pip install -e .`, so `nsm-validate` on `PATH` is the
  working tree and not the stale `site-packages` copy that misled two measurements in
  this hunt.
- **⚑ items needing a ruling before implementation:** BUG-A09. BUG-A01, A04 and A06
  were ruled 2026-09-24; BUG-A14 was parked the same day when ratification was
  disabled — see § Decisions needed. BUG-A02, A03 and A05 are fixed
  (PR #177). BUG-A01 is fixed (2026-10-02) per ruling (b); one detail beyond the
  plan: `eval_writer` now skips only scenes Layer 3 could not run on, so a scene
  listed as unknown for one unjudged outcome keeps its record.
