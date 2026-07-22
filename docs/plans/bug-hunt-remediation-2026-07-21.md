# Bug-Hunt Remediation Plan — 2026-07-21 sweep

> **CLOSED 2026-07-22.** All 28 findings fixed on `fix/bug-hunt-remediation-2026-07-21`,
> plus 4 more found while fixing them (BUG-29..BUG-32). All 26 repros are un-gated and
> permanent; the suite is **725 passed, 0 skipped**, 109/109 fixtures, BR coverage PASS.
> Three new governance rules (BR-G19, BR-G20, BR-G21), schema v1.19, report v1.1, and
> five ratchets in `tests/test_ratchets.py`. The rulings taken on the ⚑ items are
> recorded in § Decisions needed below. Findings deliberately **not** fixed are listed
> in § Left open. Full narrative: `docs/CHANGELOG.md`.

**Purpose.** A single, durable instruction file for a fix session. Each finding has a
severity, exact code anchors, the failure scenario, and fix instructions. The first 17
have run-verified failing repro tests committed on branch `chore/bug-hunt-repro-tests`;
the rest are code-read findings with a suggested test.

**Honesty note.** The ask was "include the 2 known bugs, but also find many more", with
an explicit ruling on the record that any count is a ceiling on effort, not a quota.
This sweep produced **28 findings** — 2 Critical, 4 High, 15 Medium, 7 Low. Of those,
**17 are verified by a committed failing test** (1 Critical, 4 High, 10 Medium, 2 Low)
and **11 are code-read only** (1 Critical, 5 Medium, 5 Low). Both known bugs are
included and reproduced (BUG-01, BUG-02).

The ceiling is where it is because the sweep was time-boxed to the highest-blast-radius
surfaces: the validator's verdict, the write paths that mutate a user's spec files, the
CI/exit-code contract, and the tool surface. The Pass 3 check modules — ~2,000 lines
across eleven `_pass3_*.py` files, the largest untouched body of logic in the repo —
were not swept. See § Areas not swept.

One structural observation worth more than any single finding: **five of the seventeen
verified bugs are a correct fix that landed on one branch and not its sibling.** BR-W3
fixed line-ending translation in `_rename.py` and not in `_node_write.py` (BUG-06).
`_check_tests` rejects duplicate IDs and `_check_results` does not (BUG-09). Pass 3
normalises hyphens on both sides of an outcome comparison and the serializer does not
(BUG-07, BUG-08). `validate.py` defers a root-resolution error and reports it;
`nsm_context.py` defers it and never reads it (BUG-10). The ratchets in § Ratchets are
aimed at that class specifically.

---

## How to run the repros

- Branch: `chore/bug-hunt-repro-tests` (off `main`). Files:
  - `tests/test_bughunt_repro.py` — the 17 repros (BUG-01..BUG-17)
  - `tests/bughunt_gate.py` — the env-var gate
- The repros assert the **correct** behaviour, so they FAIL while the bug is unfixed.
  They are skipped unless `STORYCOMPLETE_BUGHUNT=1`, so the default suite stays green.

Verified both ways on 2026-07-21:

| Run | Result |
|---|---|
| `STORYCOMPLETE_BUGHUNT=1 python -m pytest tests/test_bughunt_repro.py` | 17 failed — each read and confirmed to fail for its stated mechanism |
| `python -m pytest tests/ -q` | 634 passed, 17 skipped |
| `python nsm/validate.py --test` | 109/109 fixtures passed; BR coverage PASS |

```bash
# run the repros (they should fail)
STORYCOMPLETE_BUGHUNT=1 python -m pytest tests/test_bughunt_repro.py -v

# one bug at a time
STORYCOMPLETE_BUGHUNT=1 python -m pytest tests/test_bughunt_repro.py -k header_rewrite -v

# the normal suite (repros skipped)
python -m pytest tests/ -q
python nsm/validate.py --test
```

PowerShell: `$env:STORYCOMPLETE_BUGHUNT = "1"` instead of the inline prefix.

**Per-fix workflow** (failing test → fix → green):
1. Run the bug's repro with the gate on; watch it fail.
2. Apply the fix below.
3. Watch it pass, then **delete the `@bughunt` decorator from that test** so it becomes
   a permanent regression test.
4. Run the neighbouring suites: `python -m pytest tests/ -q` **and**
   `python nsm/validate.py --test`. Read the runner's own summary line — do not trust
   `$?` through a pipeline (this sweep hit a masked exit code doing exactly that).
5. Branch discipline: never commit to `main`. One fix branch per cluster, PR to merge.

Decision-flagged items (⚑) change contract or product semantics — get a ruling before
implementing. They are batched in § Decisions needed.

---

## Part 1 — Verified bugs (failing repro committed)

### BUG-03 · CRITICAL · MCP `universe_content` can write anywhere on the server
- **Where:** `tools/mcp_server.py` — `_universe_dir` (~lines 85–92). `dest = tmp_path / rel_path`.
- **Failure:** `universe_content` keys are client-supplied. `pathlib` discards the left
  operand when the right is absolute, so `{"C:/Windows/Temp/pwned.md": "..."}` writes to
  `C:/Windows/Temp/pwned.md`, not inside the temp directory. `{"../../x.md": "..."}`
  escapes by traversal. Reachable from `validate_universe`, `serialize_universe` and
  `export_context` — every hosted tool that accepts inline content. In hosted mode this
  is authenticated arbitrary file write; combined with BUG-18 it is unauthenticated.
- **Repro:** `test_inline_universe_content_cannot_write_outside_its_sandbox`.
- **Fix:** normalise and confine every key before writing:
  ```python
  root = tmp_path.resolve()
  dest = (root / rel_path).resolve()
  if dest != root and root not in dest.parents:
      raise ValueError(f"universe_content path escapes the universe directory: {rel_path!r}")
  ```
  Reject absolute paths explicitly too (`PurePosixPath(rel).is_absolute() or Path(rel).is_absolute()`)
  so the error names the real problem. `nsm/_root.py:_root_from_config` already contains
  a correct containment check — reuse its shape rather than writing a third one.

### BUG-04 · HIGH · The merge gate exits 0, silently, over zero universes
- **Where:** `nsm/_cli.py` — `_main`, the all-universes branch (~lines 440–463).
- **Failure:** `UNIVERSES_DIR.exists()` passes for an *empty* `universes/`. The loop then
  runs zero times, `overall_exit` stays 0, and nothing is printed at all. Verified:
  `mkdir -p empty/universes && cd empty && python nsm/validate.py` → exit 0, stdout `''`.
  Same silence when a universe directory exists but contains no node files (`if not
  nodes: continue`, line 451). This is the exact failure `nsm/_root.py`'s own docstring
  forbids: *"never a green run over zero universes… A validator that silently checks
  nothing is worse than no validator, because it is trusted."* BR-G12 closed this for a
  *declared* root; the default root has the same hole.
- **Repro:** `test_validating_an_empty_universe_root_is_not_reported_as_success`.
- **Fix:** after the loop, if `collected` is empty, print the resolved root and the
  reason and `return 2` (engine cannot answer), matching the BR-G12 exit-code contract.
  Separately, a universe directory that yields zero nodes should be *reported* (a warn
  line naming the directory), not skipped in silence. Add a BR ID to
  `docs/BUSINESS-RULES.md` for "a run that validated nothing is not a pass" and a fixture
  — this is a governance rule the catalogue does not currently carry.

### BUG-01 · HIGH · The authoring export offers 7 retired nodes as satisfiable world state
- **Where:** `tools/nsm_context.py` — `_world_state_map` (~line 222); same defect in
  `_graph_gaps`' `active_scenes` (~line 252) and `_character_state_map` (~line 169).
- **Failure:** all three filter `status == "stub"` only. `nsm/_participation.participates`
  excludes `stub`, `draft` **and** `deprecated`, and `_pass3_graph` line 132 refuses to
  let a non-participating source satisfy a typed precondition. Verified against
  `universes/story-complete`: 7 entries from `object.obsidian-plugin` (4) and
  `scene.spec-validated-in-obsidian` (3), all `deprecated`, are offered to the authoring
  agent as precondition sources that Pass 3 will then block. The export and the validator
  disagree about what exists.
- **Repro:** `test_world_state_export_offers_only_nodes_the_validator_accepts`.
- **Fix:** replace every `header.get("status") == "stub"` in this module with
  `nsm._participation.participates(node)` / `is_unauthored(node)` as appropriate.
  `_participation.py` exists precisely because this rule was transcribed by hand into 28
  places; `nsm_context.py` is a 29th that the BR-DP1 fix never reached. Decide per call
  site whether the question is participation or unauthoredness — the module docstring
  explains why they differ.

### BUG-05 · HIGH · `eval_result` records per-outcome failures no layer observed
- **Where:** `tools/eval_writer.py` — `write_back` (~lines 197–210).
- **Failure:** `threshold_missed` is one scene-level boolean, true when any BR-CT8
  finding exists for the scene. BR-CT8 is computed in `continuity_check.py:188-201` from
  the pass rate over covering **tests** and carries no `outcome_id`. The writer fans that
  single boolean across every traceable outcome. Concretely: a scene with 2 outcomes and
  3 covering tests, 1 of which passed, threshold 0.5 → BR-CT8 fires → the written
  `eval_result` records `o1: fail, o2: fail, pass_rate: 0.0`, although no layer observed
  either outcome failing. The inverse is worse: when the threshold is *met* every outcome
  is recorded `pass` with `pass_rate: 1.0` even though covering tests failed. `pass_rate`
  on an eval_result is therefore always exactly 0.0 or 1.0 and never the observed rate.
  This is fabricated evidence in a node the module docstring calls immutable and the
  architecture calls proof.
- **Repro:** `test_eval_result_never_records_an_outcome_failure_no_layer_observed`.
- **Fix:** ⚑ decision required — see § Decisions needed. The mechanical part: Continuity
  does not currently carry per-outcome results, only per-test outcomes joined to
  `asserts[]`. Either (a) derive each outcome's result from the outcomes of the tests
  that assert it (`results[test_id]` joined through `tests[].asserts`), which is the
  honest computation and needs no new input; or (b) record `unknown` for outcomes no
  layer judged and let `pass_rate` be over judged outcomes only. Do **not** ship (c)
  "keep the current fan-out and document it" — an immutable evidence record that
  overstates is the one thing this subsystem exists to prevent.

### BUG-09 · HIGH · Duplicate `results[]` entries silently collapse — a fail can become a pass
- **Where:** `tools/continuity_manifest.py` — `_check_results` (~lines 167–198); consumed
  at `tools/continuity_check.py:132`.
- **Failure:** `_check_tests` rejects a duplicate `test_id` with an explicit comment —
  *"A duplicate makes that join ambiguous… the join silently produces the wrong answer
  rather than failing."* `_check_results` applies no such guard. `continuity_check` then
  builds `{r["test_id"]: r["outcome"] for r in manifest["results"]}`, where the **last**
  entry wins. A manifest reporting `t1: fail` followed by `t1: pass` — exactly what a
  retry-on-failure harness emits — is recorded as a pass, and BR-CT8 never fires. The
  gate reads green over a suite that failed.
- **Repro:** `test_duplicate_result_entries_are_rejected_like_duplicate_tests`.
- **Fix:** mirror the `tests[]` guard in `_check_results`: track a `seen` set of
  `test_id` and `raise ManifestError(f"duplicate result for test_id {test_id!r}")`.
  Reuse the same wording so the two failures read as one rule.

### BUG-06 · MEDIUM · `nsm-ratify` rewrites the whole file to LF
- **Where:** `nsm/_node_write.py` — `rewrite_header` line 33 (`raw.replace("\r\n", "\n")`);
  callers `nsm/_ratify.py:92,110` compound it with `write_text(..., newline="\n")`.
- **Failure:** signing a CRLF-authored node rewrites every line of the file, body
  included. On Windows, or in any repo without `core.autocrlf` normalisation, a one-line
  approval fact produces a whole-file diff. This is verbatim the defect BR-W3 removed
  from `_rename.py`, whose comment names both directions of it; the fix landed on the
  rename path and not on its siblings. `tools/backfill_outcome_ids.py:138-176` shows the
  correct pattern (detect `had_crlf`, restore on write).
- **Repro:** `test_header_rewrite_preserves_the_files_existing_line_endings`.
- **Fix:** move `_read`/`_write` out of `nsm/_rename.py` into `nsm/_node_write.py` as the
  shared newline-preserving IO, drop the `.replace("\r\n", "\n")` from `rewrite_header`,
  and have `_ratify.sign`/`unsign` use them. `_canonical.canonicalize` must keep its own
  CRLF→LF normalisation — that one is correct and load-bearing (the hash must be
  indifferent to line endings); only the *write* path must stop translating.

### BUG-07 · MEDIUM · Serializer fails to resolve object outcomes the validator accepts
- **Where:** `tools/serialize.py` — `_resolve_preconditions` line 103
  (`(outcomes or {}).get(_norm(outcome))`) vs `nsm/_pass3_graph.py:154`
  (`_norm(outcome_id) not in {_norm(k) for k in obj_outcomes}`).
- **Failure:** the validator normalises **both sides** of the comparison; the serializer
  normalises **only the lookup key** and then indexes a dict whose keys are unnormalised.
  Every kebab-case object outcome therefore serializes `resolved: null` while passing
  Pass 3 clean. Verified in the corpus: `scene.authoring-context-exported` →
  `object.nsm-validator / validation-passed` resolves to null; all 17 of that object's
  outcome keys are kebab-case. `career-compass` is unaffected only because
  `object.onboarding` happens to use snake_case keys.
- **Repro:** `test_serializer_resolves_object_outcomes_the_validator_accepts`.
- **Fix:** normalise both sides — build `{_norm(k): v for k, v in outcomes.items()}` once
  and look up `_norm(outcome)`. See the ratchet below: `_norm` is now defined identically
  in three files and this is the drift it produced.

### BUG-08 · MEDIUM · Serializer fails to resolve scene outcomes the validator accepts
- **Where:** `tools/serialize.py` — `_resolve_preconditions` line 99
  (`wc.get("id") == outcome`, no normalisation at all) vs `nsm/_pass3_graph.py:139`.
- **Failure:** the same asymmetry, one branch over, and worse — the scene branch does not
  normalise either side. A precondition `{source: scene.build, outcome: "house_built"}`
  against a `world_change` entry `{id: "house-built"}` passes Pass 3 and serializes
  unresolved, so the Continuity setup chain silently loses that step's description.
- **Repro:** `test_serializer_resolves_scene_outcomes_the_validator_accepts`.
- **Fix:** same as BUG-07 — apply `_norm` to both sides of the `==`. Fix BUG-07 and
  BUG-08 together; they are one function and one shared helper.

### BUG-10 · MEDIUM · `nsm-context` tracebacks on the exact error it defers to prevent
- **Where:** `tools/nsm_context.py` — `UNIVERSES_ERROR` assigned at line 77, **never
  read**; `main()` line 908 does `UNIVERSES / args.universe` on `None`.
- **Failure:** with a `.story-complete.toml` naming a root that does not exist,
  `nsm-context export --universe foo` raises `TypeError: unsupported operand type(s) for
  /: 'NoneType' and 'str'` and exits 1. The comment at lines 69–71 says the deferral
  exists so the failure surfaces "as a one-line error from the command the author
  actually ran, not as an import-time traceback". Exit 1 is also the wrong code: BR-G12
  reserves 2 for "the engine is misconfigured", and `nsm-validate` correctly returns 2
  for the identical config.
- **Repro:** `test_nsm_context_reports_a_broken_universes_root_as_one_line`.
- **Fix:** at the top of `main()`, before dispatch: `if UNIVERSES_ERROR is not None and
  args.command in ("export",): print(f"Error: {UNIVERSES_ERROR}", file=sys.stderr);
  sys.exit(2)`. Keep `guide` working (it needs no universe root) and keep `root` on its
  own handler, which is already correct.

### BUG-11 · MEDIUM · `serialize.py` and `continuity_plan.py` crash at import on a broken root
- **Where:** `tools/serialize.py:60` — `UNIVERSES = resolve_universes_dir()` at module
  scope, unguarded. `tools/continuity_plan.py:373` and `tools/eval_writer.py:255` call it
  in `main()` without catching `UniverseRootError`.
- **Failure:** in a repo with a broken `.story-complete.toml`, `python tools/serialize.py
  --help` raises `UniverseRootError` as an unhandled traceback before argparse runs. So
  `--path`, documented as "overrides `--universe` lookup" and intended to bypass root
  resolution entirely, cannot be used — the import already failed. `validate.py`,
  `_rename.py`, `_ratify.py` and `backfill_outcome_ids.py` all handle this correctly and
  exit 2; three entry points do not. Classic status-set drift across seven CLIs.
- **Repro:** `test_serialize_help_works_in_a_repo_with_a_broken_universes_root`.
- **Fix:** make `serialize.py` defer like `validate.py` (module-level try/except storing
  `UNIVERSES_ERROR`, reported in `main()` with exit 2), and wrap the `resolve_universes_dir()`
  calls in `continuity_plan.main()` and `eval_writer.main()` in the same
  `except UniverseRootError → exit 2` handler. See the ratchet: this belongs in one
  shared helper, not seven copies.

### BUG-12 · MEDIUM · `_find_project_root` never walks up; it returns the cwd
- **Where:** `nsm/check_rule_coverage.py` — `_find_project_root` (~lines 67–75).
- **Failure:** the loop computes `parent = current.parent` and **never assigns it back to
  `current`**, so it tests the same directory ten times and falls through to
  `Path.cwd()`. Verified: called with `nsm/check_rule_coverage.py` from a scratch
  directory it returned the scratch directory, not the repo. `python
  nsm/check_rule_coverage.py` therefore only finds `docs/BUSINESS-RULES.md` when the
  caller happens to be standing in the repo root; run from `nsm/` or anywhere else it
  prints "ERROR: catalog not found" and exits 1. The bug is masked in CI and in
  `validate.py --test` because both pass the catalog path explicitly.
- **Repro:** `test_find_project_root_walks_up_to_the_repo_root`.
- **Fix:** add `current = parent` before the loop repeats. The `if parent == current:
  break` guard is already correct once the assignment exists.

### BUG-13 · MEDIUM · A fixture can escape the `business_rule` coverage gate entirely
- **Where:** `nsm/check_rule_coverage.py` — `collect_fixture_coverage` (~lines 189–200).
- **Failure:** a fixture with no `business_rule` key falls into a regex fallback. If the
  file mentions any BR ID *anywhere* — a comment, a `reason:` string — `inline` is truthy,
  the inner loop finds no line starting with `business_rule:`, and the fixture is added to
  **neither** `coverage` **nor** `missing`. It silently escapes the check that exists to
  guarantee every fixture declares what it covers. Only a fixture mentioning no BR ID at
  all is reported.
- **Repro:** `test_fixture_mentioning_a_br_id_without_declaring_one_is_reported_missing`.
- **Fix:** restructure so `missing` is the default outcome: attempt the YAML key, then the
  `business_rule:`-prefixed line scan, and if neither yielded an ID, append to `missing`.
  The bare `re.findall` over the whole file should not gate anything.

### BUG-14 · MEDIUM · Adding a final newline invalidates every ratification signature
- **Where:** `nsm/_canonical.py` — `canonicalize` line 95, `re.sub(r"\n+$", "\n", body)`.
- **Failure:** the substitution collapses one-or-more trailing newlines to one, but a body
  with **zero** trailing newlines has nothing to match and stays unterminated. Verified:
  `hash(body)` ≠ `hash(body + "\n")`, while `hash(body + "\n")` == `hash(body + "\n\n")`.
  So a node signed without a final newline reports BR-S19 stale the moment any
  end-of-file-fixer hook, editor-on-save, or `git` normalisation adds one — a signature
  invalidated by a change that alters no content. The docstring promises "trailing
  newlines collapsed to exactly one".
- **Repro:** `test_adding_a_final_newline_does_not_invalidate_a_signature`.
- **Fix:** ⚑ **This changes the canonical form, which ADR 0006 fixes permanently.**
  See § Decisions needed. The mechanical fix is `body = body.rstrip("\n") + "\n"`, which
  makes zero, one and two trailing newlines all equal — but it invalidates every
  signature written against a body that had no final newline. Audit the corpus first:
  `grep -L '' ` is useless here, use a script to count nodes whose file does not end in
  `\n` and whose header carries `ratified`.

### BUG-16 · MEDIUM · An empty `results[]` claims the suite answered pass/fail
- **Where:** `tools/continuity_manifest.py` — `parse_manifest` line 243,
  `"collection_only": "results" not in manifest`.
- **Failure:** a key-presence test, not a content test. A manifest carrying
  `"results": []` (or `"results": null`) reports `collection_only: False`, so the report's
  `answered` field claims `["coverage", "pass/fail"]`. But `continuity_check.py:188`
  finds nothing to judge, so BR-CT8 never fires for any scene and the run presents as
  clean. This is the failure the surrounding comment names: *"an unrun suite reported as
  passing is BR-G12's failure through another door."*
- **Repro:** `test_a_manifest_with_no_results_does_not_claim_to_answer_pass_fail`.
- **Fix:** `"collection_only": not results` (using the normalised list). Consider also
  reporting a distinct state for "results present but empty" — a suite that ran and
  collected zero outcomes is a third thing, and treating it as collection-only is
  generous but safe.

### BUG-17 · MEDIUM · The outcome-ID backfill refuses the entries it exists to stamp
- **Where:** `tools/backfill_outcome_ids.py` — `_restamp_ids` (~lines 116–131).
- **Failure:** the search needle is built from the entry's **existing** id:
  `needle = f'"id": {json.dumps(old)}'`. For an entry with no `id`, `old` is `None`, the
  needle is `"id": null`, `count()` returns 0 ≠ 1, and the function returns `None` —
  failing the whole scene with "could not restamp existing outcome ids unambiguously".
  So a scene that declares `expected_outcomes: [{"outcome": "..."}]` with no IDs — the
  single input most in need of stamping — is refused. The create path is unreachable for
  it, because that path only runs when `expected_outcomes` is absent or empty.
- **Repro:** `test_backfill_stamps_outcome_entries_that_have_no_id_yet`.
- **Fix:** when `old` is `None`, the entry has no `"id"` key to replace — insert one
  instead. Locate the entry's opening brace within the `expected_outcomes` array and
  insert `"id": "{scene-id}/o{n}", ` as the first key, or fall back to re-rendering just
  that array. Keep the ambiguity guard for the replace path.

### BUG-02 · LOW · The radial view sorts stories alphabetically while claiming topological order
- **Where:** `tools/visualize_radial.py:278` — `_topo_sort(story_ids, edges, "follows_from")`,
  under a comment reading *"Primary: dependency order (follows_from)"*.
- **Failure:** `nsm/_graph.build_edges` lines 82–83 normalise `follows_from` to its
  inverse `leads_to`, so **no edge of type `follows_from` exists in any serialize
  payload**. The topo sort sees zero edges, treats every story as a root, and returns
  `sorted(story_ids)`. The outer `sorted(story_topo, key=_story_sort_key)` is then the
  only ordering that actually applies, so stories with no scenes — or tied earliest-scene
  positions — are placed alphabetically. Verified: `story.alpha` declaring
  `follows_from: [story.zulu]` is placed at 12 o'clock with `story.zulu` opposite it,
  the reverse of causal order. The comment also mis-describes the code: it calls
  `follows_from` primary and earliest-scene the tie-break, while `sorted()` being the
  outer operation makes earliest-scene primary.
- **Repro:** `test_radial_story_ring_is_ordered_by_dependency_not_alphabetically`.
- **Fix:** change the edge type to `"leads_to"` — one word. Then correct the comment to
  match what the code does: dependency order is the tie-break applied *within* the
  earliest-scene ordering, or invert the two sorts if dependency order should genuinely
  dominate (⚑ minor: it is a visual-design choice). `tools/visualize.py` and
  `tools/mermaid_graph.py` should be checked for the same `follows_from` assumption.

### BUG-15 · LOW · A `|` in a description corrupts the exported world-state table
- **Where:** `tools/nsm_context.py` — `_render_markdown` (~lines 416–421).
- **Failure:** `world_change` descriptions are interpolated straight into a markdown
  table row. A description containing `|` — entirely legal prose, e.g. "accepts a|b as
  alternatives" — renders 6 pipes where 5 are expected, adding a ragged column. The
  export is a system-prompt injection artifact, so the corrupted row is what the
  authoring agent reads as its map of satisfiable world state. `_oneline()` at line 521
  already escapes pipes but is used only by the authoring guide, never by the export.
- **Repro:** `test_world_state_table_survives_a_description_containing_a_pipe`.
- **Fix:** route every interpolated cell in `_render_markdown` through `_oneline()`. It
  already collapses newlines too, which this path also needs — a multi-line description
  breaks the table just as badly.

---

## Part 2 — Code-read findings (no committed repro; write the test as part of the fix)

### BUG-18 · CRITICAL · The hosted MCP server binds with no auth when `SUPABASE_URL` is unset
- **Where:** `tools/mcp_server.py` — `main()` (~lines 352–364).
- **Failure:** the branch is `if transport == "stdio": … elif os.environ.get("SUPABASE_URL"):
  add_middleware(_ApiKeyMiddleware) … else: mcp.run(transport=transport, host=host, port=port)`.
  Set `MCP_TRANSPORT=streamable-http MCP_HOST=0.0.0.0` — the exact invocation in this
  module's own docstring — without `SUPABASE_URL`, and the server binds publicly with
  **no authentication middleware at all**, exposing every tool including `rename_node`,
  which writes to disk. Auth is opt-in by side effect of an unrelated env var; losing one
  variable in a deployment config silently removes it. With BUG-03 this is unauthenticated
  arbitrary file write.
- **Suggested test:** build the app the way `main()` does for `transport="streamable-http"`
  with `SUPABASE_URL` unset and assert `_ApiKeyMiddleware` is in the middleware stack —
  or, better, assert `main()` raises.
- **Fix:** ⚑ invert the default. Any non-stdio transport must refuse to start unless an
  auth backend is configured; require an explicit `MCP_ALLOW_INSECURE=1` to bind without
  one, and log loudly when it is used. Note `_ApiKeyMiddleware.dispatch` also assigns
  `status = 401` then never varies it — dead line, harmless, worth deleting while there.

### BUG-19 · MEDIUM · `get_schema` reads any file on disk named `meta.*`
- **Where:** `tools/mcp_server.py` — `get_schema` (~lines 310–315).
- **Failure:** `path = NSM_DIR / schema_file` with no traversal guard; the allowlist check
  is `path.name.startswith("meta.")`, which inspects only the basename. So
  `get_schema("../../../../some/other/repo/meta.secrets.yaml")` resolves outside `nsm/`
  and is returned. Containment is narrow (the basename must start with `meta.`) but real.
  The `path.exists()` check also runs *before* the allowlist, so the error message
  distinguishes existing from non-existing paths outside the sandbox.
- **Suggested test:** assert `get_schema("../pyproject.toml")` and a traversal to a
  `meta.*` file outside `nsm/` both return the error JSON.
- **Fix:** resolve and confine, same helper as BUG-03; check the allowlist before
  `exists()`. Better still, enumerate `NSM_DIR.glob("meta.*.yaml")` and accept only exact
  membership — the set is small and known.

### BUG-20 · MEDIUM · The eval-writer silently drops evidence when a scene file is not where it expects
- **Where:** `tools/eval_writer.py` — `_scene_path` (~lines 235–237) and its caller
  (~lines 212–214).
- **Failure:** `_scene_path` only looks at `universe_dir / "scenes" / f"{scene_id}.md"`.
  `load_nodes` uses `rglob("*.md")`, so any scene in a nested directory — or any file
  whose name differs from its declared `id` — is not found, and the caller does a bare
  `continue`. A scene that *was* evaluated then gets no eval_result and no warning. Silent
  loss of the run's evidence, in the subsystem whose whole claim is that proof is
  recorded.
- **Suggested test:** a universe with `scenes/nested/scene.x.md`; assert `write_back`
  either finds it or raises, and never silently returns fewer records than scenes judged.
- **Fix:** resolve scene paths from `load_nodes(universe_dir)` (path is on `NodeFile`)
  instead of reconstructing the filename. If a judged scene still cannot be located, raise
  — a missing input is not a reason to write nothing quietly.

### BUG-21 · MEDIUM · The BR coverage gate disables itself when the catalogue is unreadable
- **Where:** `nsm/check_rule_coverage.py` — `check_coverage` (~lines 257–262).
- **Failure:** `if not all_ids: … return True, messages  # Don't block if catalog unreadable`.
  If `docs/BUSINESS-RULES.md` is emptied, corrupted, moved, or its table format changes
  so the row regex stops matching, the gate emits a WARN and **passes**. `validate.py
  --test` prints the warning among ~110 lines of fixture output and exits 0. The single
  gate that guarantees every enforced rule has a fixture fails open on damage to the very
  file it reads.
- **Suggested test:** `check_coverage` against an empty catalogue returns `passed=False`.
- **Fix:** ⚑ decide fail-open vs fail-closed. Recommendation: fail closed. A catalogue
  that parses to zero rules in a repo that has `nsm/test/` fixtures is damage, not a
  legitimate state — distinguish "file absent" (skip, the installed-engine case already
  handled by the caller) from "file present and yields no rules" (fail).

### BUG-22 · MEDIUM · `--perspective` is silently ignored on universes without `scoped_overlay`
- **Where:** `nsm/validate.py` — `validate_universe` (~lines 166–171);
  `nsm/_cli.py:_check_perspective_compat` warns to **stderr** only.
- **Failure:** `if perspective and scoped_overlay:` — when the universe does not declare
  `scoped_overlay: true`, the filter silently does not apply and the full universe is
  validated. The stderr warning is easy to miss in CI, and the JSON output carries no
  record that the requested scoping did not happen, so a machine consumer cannot tell a
  scoped run from an unscoped one. Accepted-but-not-enforced input (defect class 7).
- **Suggested test:** `--perspective x --format json` on a universe without
  `scoped_overlay` must either fail or mark the result as unscoped.
- **Fix:** ⚑ make it an error (exit 1) or add `"perspective_applied": false` to the JSON
  result. Erroring is more in keeping with this repo's "absence is not approval" stance.

### BUG-23 · MEDIUM · `--test` reports "All fixtures passed" when fixtures were skipped
- **Where:** `nsm/validate.py` — `run_test_mode` (~lines 410–416).
- **Failure:** the summary is `f"{passed}/{passed + failed} fixtures passed"` — skipped
  fixtures are excluded from the denominator, then `"All fixtures passed."` prints
  unconditionally when `failed == 0`. CLAUDE.md's pre-PR gate says "all fixtures must
  pass"; a run where the golden fixtures all skipped prints `94/94 … All fixtures passed`
  and exits 0. In-repo the BR-G15 branch makes the skip path hard to reach, so this is
  latent rather than active — but it is the reporting layer of the exact
  green-over-nothing class as BUG-04.
- **Suggested test:** force a skip and assert the summary names it and the wording does
  not claim completeness.
- **Fix:** include skips in the denominator and change the final line to
  `f"All {passed} fixture(s) passed ({skipped} skipped)."` when `skipped` is non-zero.

### BUG-24 · LOW · `_graph_gaps` reports stub scenes as orphans while excluding them elsewhere
- **Where:** `tools/nsm_context.py` — `_graph_gaps`, `orphan_scenes` (~line 315).
- **Failure:** every other list in this function is built from `active_scenes`;
  `orphan_scenes` iterates the unfiltered `scenes` dict, so a stub scene not yet placed in
  a story is reported as "not in any story" — which is the normal, expected state of a
  stub. False positives in the gap report the authoring agent is told to act on.
- **Fix:** iterate `active_scenes`, or better `participating` per BUG-01's fix.

### BUG-25 · LOW · `_graph_gaps` crashes on a non-string `preconditions[].source`
- **Where:** `tools/nsm_context.py` — `_graph_gaps` (~line 279),
  `p["source"].startswith("scene.")`.
- **Failure:** guarded by `isinstance(p, dict) and "source" in p` but not by the type of
  the value. A header with `{"source": null}` or `{"source": ["scene.a"]}` raises
  `AttributeError`. `nsm_context` runs on unvalidated repos by design — it is the
  authoring-support tool an author reaches for *before* the universe is clean — so it
  cannot assume Pass 1 has run.
- **Fix:** `isinstance(p.get("source"), str) and p["source"].startswith("scene.")`. Sweep
  the module for the same assumption.

### BUG-26 · LOW · `reachable_from` documents BFS and implements DFS
- **Where:** `nsm/_graph.py` — `reachable_from` (~lines 229–237). The docstring says
  "Iterative BFS, not a memoised DFS"; `queue.pop()` takes from the end, making it LIFO.
- **Failure:** the returned value is a set, so no current caller is affected. It is a
  correctness trap for the next person who adds a distance- or path-sensitive traversal
  and trusts the docstring.
- **Fix:** `collections.deque` with `popleft()`, or correct the docstring. One line either
  way; pick the one the next traversal will need.

### BUG-27 · LOW · `find_cycle` recurses per node and will hit the recursion limit
- **Where:** `nsm/_graph.py` — `find_cycle`'s inner `walk` (~lines 255–269).
- **Failure:** plain recursive DFS. Fine at the corpus's stated scale ("213 nodes in the
  largest universe"), but a consuming repo with a long `follows_from` chain past ~1000
  hops raises `RecursionError` out of the validator rather than reporting a finding. The
  engine is sold to repos larger than this one.
- **Fix:** convert to an explicit stack, or note the bound in
  `nsm/meta.scalability-constraints.yaml`, which exists for exactly this kind of
  known limit.

### BUG-28 · LOW · Context export into a universe directory can poison that universe
- **Where:** `tools/nsm_context.py` — `export_context` (~line 834), default
  `dest = universe_dir / f"{universe_name}.context{ext}"`.
- **Failure:** the export writes a `.md` file **into** the universe directory that
  `load_nodes` will `rglob`. Harmless for every current universe name, because
  `_infer_type_from_filename` matches prefixes like `story.` (with the dot) and
  `story-complete.context.md` does not match. But a universe directory named exactly
  `scene`, `story`, `character`, `object`, `location`, `rule`, `arc`, `condition` or
  `universe` produces `scene.context.md`, which the parser claims as a node, fails to
  find a header in, and blocks Pass 1 on permanently (BR-S18). Reachable via `--path`
  against a consuming repo's layout.
- **Fix:** default the export outside the universe directory (alongside it, or to cwd), or
  refuse a default destination whose basename would match a type prefix.

---

## Suggested fix order (dependencies + payoff)

1. **BUG-03 + BUG-18 + BUG-19** — the MCP server. One surface, one containment helper,
   and the two Criticals compound each other: fix auth and path confinement together, and
   do it before anything is hosted. Nothing else depends on these.
2. **BUG-04** — the merge gate reporting success over nothing. Highest trust cost of any
   finding, and the fix is small. Needs a new BR ID + fixture, so it carries the most
   process overhead; start it early.
3. **BUG-09 + BUG-16** — `continuity_manifest.py`, two guards in one file, both fail-open
   in the gate. Ship together.
4. **BUG-05 + BUG-20** — the eval-writer. BUG-05 needs a ruling first (§ Decisions), and
   both touch `write_back`; do them in one pass once the ruling lands.
5. **BUG-01 + BUG-24 + BUG-25** — `nsm_context.py` participation and robustness. One
   module, one rule (`participates`), three call sites.
6. **BUG-07 + BUG-08** — one function, one shared helper. Land with the `_norm` ratchet.
7. **BUG-10 + BUG-11** — root-resolution handling across the three unguarded entry points.
   Land with the shared-helper ratchet so the fourth CLI cannot repeat it.
8. **BUG-06** — line-ending preservation. Moves `_read`/`_write` between modules, so it
   touches `_rename.py`; run `tests/test_rename.py` alongside.
9. **BUG-12 + BUG-13 + BUG-21** — `check_rule_coverage.py`. BUG-21 needs a ruling.
10. **BUG-02 + BUG-15 + BUG-23 + BUG-26 + BUG-27 + BUG-28 + BUG-17 + BUG-22** — the
    remainder, independent, any order.
11. **BUG-14** last — it changes a permanently-fixed canonical form and needs a corpus
    audit plus a ruling. Nothing else depends on it, and doing it late means fewer
    re-signings.

**Interactions to watch.** Fixing BUG-04 will make any CI job that currently runs the
validator over a root it does not actually populate start failing — that is the point,
but check the GitHub Action (`action.yml`) and `templates/spec-repo/` hooks before
merging. Fixing BUG-07/BUG-08 changes serializer output, so
`test.golden-*` fixtures and any committed `.json` exports may need regenerating. Fixing
BUG-14 invalidates existing signatures by design.

---

## Ratchets — stop these classes coming back

Five of the seventeen verified bugs are one-sided fixes. Rules, not vigilance:

| Ratchet | Kills | How |
|---|---|---|
| One `_norm` helper in `nsm/_common.py`, imported by all three call sites | BUG-07, BUG-08 | Delete the three local `_norm = lambda …` definitions (`serialize.py:86`, `_pass3_graph.py:135`, `_pass3_narrative.py:141`). Add a pytest asserting no module defines a local `_norm`. |
| One `resolve_root_or_exit()` in `nsm/_common.py` used by every CLI entry point | BUG-10, BUG-11 | A test that imports every `[project.scripts]` target and asserts each handles `UniverseRootError` with exit 2. The console-script table in `pyproject.toml` is the enumeration. |
| One newline-preserving `_read`/`_write` pair in `nsm/_node_write.py` | BUG-06 | A test that round-trips a CRLF node through every write path (`rename`, `ratify`, `backfill`, `eval_writer`) and asserts endings survive. Parametrise over the paths so a fourth writer must opt in. |
| `participates()` is the only status predicate outside `_participation.py` | BUG-01, BUG-24 | Grep-based test: no file outside `nsm/_participation.py` may contain `status") == "stub"` or `status") in (`. This is the BR-DP1 lesson stated as a rule instead of a comment. |
| A path-confinement helper used by every filesystem write from external input | BUG-03, BUG-19 | `confine(root, rel) -> Path` in one place, raising on escape. `nsm/_root.py:_root_from_config` already has the correct containment logic to lift. |

Put the BUG id in each rule's failure message so the next hunt does not re-derive the
analysis.

---

## Areas not swept (honest gaps — a second hunt would start here)

- **The Pass 3 check modules** — `_pass3_graph.py` (761 lines), `_pass3_coverage.py`,
  `_pass3_invest.py`, `_pass3_spidr.py`, `_pass3_propp.py`, `_pass3_arc.py`,
  `_pass3_node_state.py`, `_pass3_telemetry.py`, `_pass3_universe_role.py`. ~2,000 lines
  and the single largest unswept body. This is where a check that silently passes a bad
  spec would live, and it is the highest-value target for a second hunt. I read only the
  two precondition-resolution checks, and both yielded findings (BUG-07, BUG-08) — the
  hit rate suggests more.
- **`_pass1.py` (464 lines) and `_pass2.py`** — read only for how they are gated, never
  for what they check or fail to check.
- **`_meta.py` (441 lines)** — the meta-file loader and enum registry. `test_meta_loader.py`
  and `test_enum_registry_drift.py` exist; I did not read either the code or the tests.
- **`_variables.py` / variable injection** — `resolve_variables` in `serialize.py` was
  read but not probed. Its list-indexing and ID-chaining branches
  (`serialize.py:163-178`) look like the shape that hides an off-by-one or a type
  confusion; `tests/test_variable_resolution.py` exists and was not reviewed.
- **`tools/extract_pytest.py` (275 lines)** — the Continuity manifest extractor, the
  Layer 0 input. Not opened. It is the boundary where a consuming repo's real test suite
  meets this engine, so a defect there is a defect in every consumer's gate.
- **`tools/build_plugin.py`, `plugin/`, `action.yml`, `templates/spec-repo/` hooks** — the
  distribution and CI surface. `action.yml` in particular is the in-runner merge gate and
  deserves the same exit-code scrutiny BUG-04 got; I only read the Python side.
- **`tools/auth.py`** — the hosted-mode API key validation. Directly adjacent to BUG-18
  and not read. Any hunt that treats BUG-18 as real must read this next.
- **`tools/visualize.py`, `mermaid_graph.py`, `_slices.py`** — read-only output, low blast
  radius, deprioritised. `visualize.py` and `mermaid_graph.py` should still be checked for
  the same `follows_from` assumption as BUG-02.
- **Mutation testing** — not run. A scoped `mutmut` pass over `nsm/_pass3_*.py` and
  `tools/continuity_check.py` is the highest-signal way to aim the second hunt, and would
  pair naturally with sweeping the Pass 3 modules.
- **Concurrency, money, time zones** — the classic classes have no surface here. No
  currency, no scheduler, no shared mutable state, single-process CLI. Deliberately
  skipped, not overlooked. The one clock dependency (`generated_at` in serializer output)
  is already documented as non-deterministic and handled by consumers.

---

## Known-not-bugs (do NOT re-file)

- **`_check_tests` duplicate `test_id`** — correctly guarded at
  `continuity_manifest.py:140`. Only `results[]` is unguarded (BUG-09).
- **`backfill_outcome_ids.py` line-ending handling** — correct. It detects `had_crlf` and
  restores on write (lines 138, 176). It is the reference implementation for BUG-06's fix.
- **`_canonical.canonicalize` normalising CRLF→LF** — correct and load-bearing. A content
  hash must be indifferent to line endings. Only the *write* paths must stop translating.
- **`_topo_sort_stories` in `nsm_context.py` double-counting `follows_from`/`leads_to`** —
  investigated; it is self-cancelling. Both the in-degree increment and the successor
  append happen on each declaration, so Kahn's decrements balance.
- **`serialize_universe` writing `{universe}.json` into the universe directory** — safe.
  `load_nodes` globs `*.md` only. The `.md` sibling of this concern is BUG-28.
- **`_cli.py` ignoring `UNIVERSES_DIR_ERROR` in the `--path` branch** — deliberate and
  documented (lines 404–410): an explicit path must still work in a repo with a broken
  config. This is the behaviour BUG-11 says `serialize.py` should have.
- **Pass 4 gating on Pass 2 rather than Pass 3** — deliberate, documented at
  `validate.py:128-130`.
- **`_result_from_issues` not letting `inform` colour the result** — a ratified decision
  (ADR 0003, BR-G14), explained at length in `validate.py:76-91`.

---

## Left open — found while fixing, deliberately not fixed

Each is real, reproduced, and outside what the rulings covered. Named here so the next
sweep inherits the analysis instead of re-deriving it.

- **BUG-32 · the serializer has no `condition.` branch.** `_resolve_preconditions`
  handles `scene.` and `object.` sources only, so all 7 `condition.`-sourced
  preconditions in `curse-of-strahd` serialize `resolved: null` — the same
  validator/serializer disagreement as BUG-07 and BUG-08, from a different cause. Pass 3
  accepts them silently (a `condition.` node has neither `world_change` nor `outcomes`,
  so both branches of the check are skipped). Fixing it means deciding what a
  condition-sourced precondition resolves to — presumably `{id, description: assertion}`
  — which changes the serialized contract the Continuity setup chain reads.
- **BUG-33 · a typed precondition with `"outcome": null` passes every layer.**
  `universes/curse-of-strahd/scenes/scene.vallaki-arrival.md:17`. `_is_typed_precondition`
  tests only for key presence, so the entry is treated as typed, and every downstream
  check compares against `None` without objecting. Live in the corpus today.
- **`_UNTESTABLE_STATUSES` is a fifth answer to the participation question.**
  `continuity_check.py:59` and `continuity_plan.py` share `frozenset({"stub",
  "deprecated"})`, which excludes retired and unwritten scenes but **not `draft`** — so
  Continuity demands a covering test for a scene still being authored, where
  `_participation.participates` would not. Deliberate on the plan side and documented
  there; flagged because the pinning test in `test_ratchets.py` exempts it by name, and
  an exemption nobody revisits is how the original five answers arose.
- **`requirements.txt` still lists `httpx` and `uvicorn` as direct dependencies.** Both
  are now transitive via `mcp` (they were removed from the `[mcp]` extra with the hosted
  transport), so nothing is false — but the lockfiles would need regenerating to drop
  them, and doing that mid-remediation risked version churn across the dev environment.
- **`nsm-context root` exits 1, not 2,** on an unresolvable root. Left alone because this
  plan explicitly called that handler correct; noted only because BR-G12 reserves 2 for
  this exact condition everywhere else, and the pre-commit hook only tests for non-zero.

---

## Decisions needed (⚑) — RULED 2026-07-22

1. **BUG-05** → *join through `tests[].asserts`, with a new `unknown` value.* Computed in
   `continuity_check._layer_3` (report v1.1) rather than in the writer, because that is
   the layer holding both maps; `pass_rate` over judged outcomes only; all-unknown is
   `inconclusive`. Schema v1.19.
2. **BUG-14** → *fix now.* Corpus audit first: 952 hashable nodes here and every `.md` in
   Chronium, both ways, **zero hash changes**. Recorded in ADR 0006 § One correction.
3. **BUG-18** → *delete the hosted path entirely.* Supabase is not this product's auth
   backend, so `tools/auth.py`, the middleware, `Dockerfile`, `fly.toml` and the schema
   reference are gone rather than defaulted-off; `nsm-mcp` serves stdio and exits 2 on
   anything else. Phase 4 shelved in ROADMAP.
4. **BUG-21** → *fail closed* (BR-G20). File-absent stays a skip; present-and-empty fails.
5. **BUG-22** → *both* (BR-G21). CLI exits 1; `validate_universe()` records
   `perspective_applied` for embedders that never see a CLI.
6. **BUG-02** → *dependency order dominates,* earliest-scene as the tie-break within it.

<details>
<summary>Original text of the decision items</summary>

1. **BUG-05, eval-writer per-outcome results.** Compute each outcome's result by joining
   through `tests[].asserts` to `results[test_id]` (recommended — honest, needs no new
   input), or record `unknown` for outcomes no layer judged? Either changes the
   `eval_result` node's semantics, and the first `eval_result` written freezes the
   format per ADR 0006.
2. **BUG-14, canonicalization trailing newline.** ADR 0006 fixes the canonical form
   permanently. Fixing the asymmetry invalidates signatures on any node whose file lacks
   a final newline. Options: (a) fix and re-sign the affected corpus, (b) leave it and
   document the trap in `ratification_semantics`, (c) fix behind a canonicalization
   version field. Needs a corpus audit first.
3. **BUG-18, MCP auth default.** Refuse to bind non-stdio transports without an auth
   backend? This breaks any existing deployment that relies on the current permissive
   default — which is the point, but it is your call whether it ships as a breaking
   change or behind `MCP_ALLOW_INSECURE=1`.
4. **BUG-21, coverage gate fail-open.** Fail closed when the catalogue parses to zero
   rules? Recommended, but it changes `validate.py --test` behaviour for anyone with a
   non-standard catalogue format.
5. **BUG-22, `--perspective` on a universe without `scoped_overlay`.** Hard error, or a
   `perspective_applied: false` field in the JSON result?
6. **BUG-02, radial story ordering.** After the one-word fix, should dependency order
   dominate earliest-scene position, or remain the tie-break? Visual-design call.

---

</details>

---

## Bookkeeping for the fix session

- **Branch discipline:** repros are on `chore/bug-hunt-repro-tests`. Never commit to
  `main`. Branch each fix cluster off that branch (or rebase it onto your fix branch) so
  the repros travel with the fixes; PR to merge, per the repo's git workflow.
- **Every fixed bug:** delete the `@bughunt` decorator from its test so it becomes a
  permanent regression test. That is the whole point of the gate.
- **The docs-first sequence is not optional here.** Several fixes are validator-behaviour
  changes and must follow CLAUDE.md § Development Workflow: `docs/BUSINESS-RULES.md` →
  `universes/story-complete/` self-model → `nsm/meta.*.yaml` → `nsm/test/` fixture →
  implementation. BUG-04 in particular needs a new BR ID (nothing in the catalogue
  currently says "a run that validated nothing is not a pass"), and BUG-05/BUG-09/BUG-16
  touch catalogued BR-CT rules whose fixture expectations will move.
- **Self-model currency:** BUG-01, BUG-04, BUG-05 and BUG-09 all change what a tool does.
  Inspect `universes/story-complete/` for each and run
  `python nsm/validate.py --universe story-complete` before and after — CLAUDE.md makes
  this non-deferrable.
- **Schema changes:** only BUG-14 plausibly touches `meta.schema.yaml`
  (`ratification_semantics`), and only if option (c) is chosen. Re-read the changelog
  block at the top of that file first.
- **⚑ items needing a ruling before implementation:** BUG-05, BUG-14, BUG-18, BUG-21,
  BUG-22, BUG-02 (minor).
