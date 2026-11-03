# Bug-hunt remediation — 2026-11-03

**Purpose.** The single instruction file for a fix session. Each finding has a severity, code
anchors, a concrete failure, and fix instructions. BUG-D01–D11 have run-verified failing repros
on branch `chore/bug-hunt-repro-tests-2026-11-03`; BUG-D12–D15 are code-read only.

**Status (2026-11-03): all fixed.** D01 to D15 are fixed on the same branch, plus **BUG-D16**,
found while fixing D01: the editor hook resolved the universe root from the edited file's own
folder, so in a default-layout spec repo (`universes/` at the top, no `.story-complete.toml`)
it found no root and validated nothing. It now resolves from the project directory. Every
repro is un-gated and runs in the normal suite (13 cases). The four code-read findings got
tests as part of their fix: D12 to D14 in `tests/test_workflows.py`, D15 in
`tests/test_protect_files.py`. Rulings applied: D05 blocks (BR-I23), D10 is ADR 0006's third
correction (0 of 1,731 hashes move), D15 extends the fence to Bash and PowerShell. Final run:
`pytest` 911 passed, 0 skipped; fixtures 131/131.

**Honesty note.** Asked for up to 25, with the count ruled a ceiling, not a quota. This sweep
produced **15 findings: 11 verified by a failing test** (12 failing test cases; D05 is parametrised)
**and 4 code-read**. The ceiling is low because four earlier hunts (2026-07-21, 08-28, 09-25,
09-26; 60+ findings, all fixed) already swept every module under `nsm/` and `tools/`. This
sweep went where they had not: the hooks and merge-gate wiring, `tools/backfill_outcome_ids.py`,
and the code merged since 2026-09-26, read for siblings of the fixes it contains.

| Severity | Verified | Code-read |
|---|---|---|
| HIGH | D01, D02 | — |
| MEDIUM | D03, D04, D05, D06 | D12, D13 |
| LOW | D07, D08, D09, D10, D11 | D14 |
| INFO ⚑ | — | D15 |

## How to run the repros

Branch `chore/bug-hunt-repro-tests-2026-11-03` (off `main` @ `83d7214`). One file:
`tests/test_bughunt_repro_2026_11_03.py`, reusing the gate in `tests/bughunt_gate.py` and the
helpers in `tests/test_bughunt_repro_2026_08_28.py` and `tests/test_pre_commit_hook.py`.

    STORYCOMPLETE_BUGHUNT=1 python -m pytest tests/test_bughunt_repro_2026_11_03.py -v   # 12 fail
    python -m pytest tests/ -q                                                            # 872 passed, 12 skipped
    python nsm/validate.py --test                                                         # 130/130

(PowerShell: `$env:STORYCOMPLETE_BUGHUNT = "1"` before the first command.) The three pre-commit
repros (D03, D04, D08) need Git's bash; they skip without it.

**Per-fix workflow:** run the repro with the gate on and watch it fail → apply the fix → watch it
pass → **delete the `@bughunt` decorator from that test only** → run `python -m pytest tests/ -q`
and `python nsm/validate.py --test`. The repro then guards the bug forever. Validator changes
(D08) follow CLAUDE.md's sequence: BUSINESS-RULES → self-model → schema → fixture → code.

Findings marked ⚑ change a contract or a permanent format — get a ruling before implementing.

---

## Part 1 — Verified (failing repro committed)

### BUG-D01 · HIGH · The editor hook's findings never reach Claude
- **Where:** `templates/spec-repo/.claude/hooks/validate_node.py` `main()` lines ~159–171 (the
  `.claude/hooks/` copy is byte-identical — fix both).
- **Failure:** the hook prints its BLOCKING/WARNINGS report with `print()` and exits 0. For a
  PostToolUse hook, Claude Code's docs say: "For most events, Claude Code writes stdout to the
  debug log and doesn't show it in the transcript" (PostToolUse is not an exception), and "To
  surface a warning to Claude from a PostToolUse ... hook, exit 2 instead so Claude sees the
  stderr." So an edit that adds `"location": "location.ghost"` produces a blocking finding that
  nobody sees. This breaks three written claims: the hook docstring ("Injects ... into the next
  Claude turn"), the spec-repo README ("feeds blocking findings straight back into the session"),
  and ROADMAP ("The local tier enforces in Claude Code only, because a PostToolUse hook runs").
- **Repro:** `test_editor_hook_delivers_blocking_findings_to_claude`.
- **Fix:** when there are findings, write the report to **stderr** and `sys.exit(2)`, or print
  `{"hookSpecificOutput": {"hookEventName": "PostToolUse", "additionalContext": "<report>"}}` on
  stdout and exit 0. The repro accepts either. Exit 2 is the simpler one and matches the
  docs' own advice. Keep warnings-only edits on the same channel (Claude should see warns too,
  per the docstring). Also send the "[NSM] validator not found" and root-error messages (lines
  ~55 and ~126) through the same channel; they have the same problem.

### BUG-D02 · HIGH · The backfill renumbers stable outcome IDs
- **Where:** `tools/backfill_outcome_ids.py` `backfill_scene()` lines ~225–252 and
  `_restamp_ids()` ~176–199.
- **Failure:** a scene declares `expected_outcomes` `[scene.x/o1, scene.x/o2, scene.x/o3]`. The
  author deletes o1 and re-runs the tool (its docstring says a re-run is a no-op). The tool
  restamps by array position: o2→o1, o3→o2. BR-S20 and `meta.schema.yaml`
  (`scene.expected_outcomes.id`) say the ID "is stable under reordering and deletion" and
  "deleting a bullet does not renumber the survivors". Every test manifest (`asserts: [...]`)
  and every immutable `eval_result.outcome_detail` keyed on those IDs now points at a different
  requirement, so a passing test is silently credited to the wrong outcome. Reordering
  `[o2, o1]` fails differently: the swap trips the ambiguity guard and the scene errors out.
- **Repro:** `test_backfill_keeps_existing_outcome_ids_after_a_deletion`.
- **Fix:** an entry whose `id` already matches `^{re.escape(scene_id)}/o[1-9]\d*$` keeps it.
  Only entries with no id, or a non-canonical (hand-authored semantic) id, get a new one,
  numbered from `max(existing n) + 1` upward, so the positional restamp of semantic ids the
  docstring describes still happens for those entries only. Apply the same rule in both the
  surgical path and the re-render path. Update the module docstring, which currently describes
  the positional restamp as intended.

### BUG-D03 · MEDIUM · Moving a node to another universe leaves its old universe unchecked
- **Where:** `templates/spec-repo/pre-commit` line ~55 (`git diff --cached --name-only
  --diff-filter=ACMRD`).
- **Failure:** `git mv universes/demo/objects/object.o.md universes/other/objects/object.o.md`.
  `git diff` finds renames by default, and `--name-only` prints only the new path, so the hook
  validates `other` and never `demo`. `demo`'s `scene.s` still references `object.o`, and the
  commit goes through with a dangling reference. This is BUG-A16 through a side door: A16 added
  `D`, but a move is not reported as a delete.
- **Repro:** `test_moving_a_referenced_node_to_another_universe_validates_the_source`.
- **Fix:** add `--no-renames` to that `git diff` call. A move then lists as one `D` and one `A`,
  and both universes get validated.

### BUG-D04 · MEDIUM · The pre-commit hook validates the working tree, not the commit
- **Where:** `templates/spec-repo/pre-commit` line ~72 (`nsm-validate --universe "$u"` reads
  files on disk).
- **Failure:** edit `scene.s` to reference `object.missing`, `git add` it, then fix the file in
  the editor without re-staging. The hook validates the fixed file on disk, passes, and the
  broken staged version is committed.
- **Repro:** `test_the_hook_validates_the_staged_content_not_the_working_tree`.
- **Fix:** validate a snapshot of the index. Export the staged tree to a temp dir
  (`git checkout-index --all --prefix="$tmp/"`, copying `.story-complete.toml` along with it)
  and run `nsm-validate --path "$tmp/$match_prefix$u"` for each touched universe. Clean up with
  `trap`. Don't use `git stash --keep-index`: it rewrites the author's working tree and is easy
  to get wrong when a hook is interrupted.

### BUG-D05 · MEDIUM · A typed story entry condition is never resolved ⚑
- **Where:** `nsm/_pass2.py` (no read of `entry_conditions`) and `nsm/_pass3_graph.py`
  `_p3_check_cross_story_coherence` (~lines 395–445, which reads only `condition_id` and whether
  a `source` key exists).
- **Failure:** `story.s` declares `entry_conditions: [{"source": "scene.ghost", "outcome":
  "done"}]` or `[{"source": "scene.a", "outcome": "typo-not-declared"}]`. The validator reports
  nothing. A scene precondition with the same shape is blocked by BR-I1/BR-I8, and the schema
  calls entry conditions "equivalent to a scene precondition applied to the whole journey".
  BR-S24's null-outcome check (`_p1_check_precondition_outcomes`) is likewise scoped to scenes
  only.
- **Repro:** `test_a_typed_story_entry_condition_must_resolve[missing-source|undeclared-outcome]`.
- **Fix:** add a BR (or extend BR-I8's condition to cover `story.entry_conditions`). A typed
  entry must name a node that exists (Pass 2), and the outcome must be declared in that
  source's `world_change[]` / `outcomes{}`, or the source must be a `condition.` node (Pass 3).
  Reuse the scene check's `normalize_outcome_id` path; don't write a second comparison. Extend
  the BR-S24 Pass 1 check to `("scene", "story")`. Follow the docs-first sequence: BR row →
  self-model scene → fixture → code. The repro accepts block or warn on any field containing
  `entry_conditions`.
- **⚑ Ruling:** block (matching BR-I8) or warn? **Measured:** the corpus has 54 story entry
  conditions, 8 of them typed, and **0 of the 8 would fail**. A blocking check costs nothing
  today.

### BUG-D06 · MEDIUM · A validator crash is a silent pass in the editor hook
- **Where:** `validate_node.py` `main()` lines ~138–145.
- **Failure:** the validator crashes (traceback on stderr, empty stdout) → `json.loads` fails →
  `sys.exit(0)` with no output. The same happens for `universes: []`. The hook's own comment
  (~124) calls a silent no-op the worst failure. Here it fires exactly when the validator broke.
- **Repro:** `test_editor_hook_reports_a_validator_crash_instead_of_passing`.
- **Fix:** if `result.returncode not in (0, 1)`, or stdout doesn't parse, or `universes` is empty,
  report through the D01 channel: "[NSM] validator failed (exit N): <last 20 lines of stderr>".
  Fix together with D01.

### BUG-D07 · LOW · The protected-file fence's reason never reaches Claude
- **Where:** `.claude/hooks/protect_files.py` `main()` lines ~99–110 and ~115–132.
- **Failure:** the fence blocks correctly (exit 2), but it writes its explanation to stdout. For
  an exit-2 block, "the message that comes with the block is your hook's stderr", which is
  empty. Claude sees a block with no reason, so the four-step approval protocol never reaches it.
  LOW because the fence itself holds.
- **Repro:** `test_protected_file_block_reason_reaches_claude`.
- **Fix:** `print(..., file=sys.stderr)` for both messages. Also do the `reconfigure` call on
  `sys.stderr` (line 82 only does stdout), or the emoji will reintroduce the cp1252 crash the
  comment there describes.

### BUG-D08 · LOW · A universe root with regex characters matches nothing in pre-commit
- **Where:** `templates/spec-repo/pre-commit` line ~56 (`grep -E "^${match_prefix}..."`).
- **Failure:** `universes_root = "spec+v2/universes"` (the config loader accepts it). The prefix
  goes into an ERE unescaped, so `c+` means "one or more c" and never matches the literal
  `spec+v2/`. No staged path matches, and the hook exits 0 having validated nothing. Same for
  `(`, `[`, `.`, `*`, `?`, `{`, `|`.
- **Repro:** `test_a_root_with_regex_characters_is_still_validated`.
- **Fix:** don't build a regex from the prefix. Filter in bash instead:
  `while IFS= read -r p; do case "$p" in "$match_prefix"*/*.md) ...` (a quoted variable in a
  `case` pattern is matched literally), or escape it first with
  `sed 's/[][\.*^$+?(){}|/]/\\&/g'`.

### BUG-D09 · LOW · The BUG-A01 branch brought back the BUG-C01 crash
- **Where:** `tools/continuity_check.py` `_layer_3()` line ~237.
- **Failure:** the branch added for BUG-A01 does `scene.get("pass_threshold", 1.0)` and then
  `f"{threshold:.2f}"`. The sibling branch 14 lines below carries the BUG-C01 fix and a comment
  explaining why that form is wrong. A plan scene with `pass_threshold: null` whose covering test
  has no result crashes the run with
  `TypeError: unsupported format string passed to NoneType.__format__`. LOW because Pass 1 now
  blocks a null threshold and `continuity_plan.py` turns null into 1.0, so only a hand-made or
  stale plan file reaches this.
- **Repro:** `test_null_threshold_on_an_unjudged_scene_is_a_finding_not_a_traceback`
  (also accepts a `ManifestError` refusal).
- **Fix:** read the threshold once, before the `if/elif`, with the explicit-None form, and use
  it in both branches. Ratchet: add a test to `tests/test_ratchets.py` that fails on any
  `.get("pass_threshold", ` in `tools/` or `nsm/`.

### BUG-D10 · LOW · Trailing spaces on a final line with no newline change the content hash ⚑
- **Where:** `nsm/_canonical.py` `canonicalize()` lines ~100–113.
- **Failure:** `[ \t]+\n` strips trailing whitespace only from lines that end in a newline, and
  the final newline is normalised afterwards. A body ending `"...last line   "` (no newline)
  keeps its spaces. Add the newline (an editor or EOF fixer) and they are stripped, so the two
  hashes differ. This is the BUG-14 false-stale case surviving in one corner, and it applies to
  the preamble region too. LOW because ratification is switched off and `eval_writer` never
  writes trailing whitespace.
- **Repro:** `test_adding_a_final_newline_after_trailing_spaces_does_not_change_the_hash`
  (control checked: the same body without the spaces already hashes equal).
- **Fix:** normalise the final newline *before* stripping trailing whitespace. For both regions,
  `region = region.rstrip("\n") + "\n"`, then `re.sub(r"[ \t]+\n", "\n", region)`. For the
  preamble, keep "empty stays empty".
- **⚑ Ruling:** ADR 0006 allows only corrections that make the code match the stated rule. This
  is one, but say so in ADR 0006 as a third correction. **Measured:** of 1,723 files carrying a
  ```json header fence, 1 is affected, and it is `.untracked/NARRATIVE-FRAMEWORK-PLAN.md`,
  which is not a node. **0 universe or fixture nodes change hash, 0 signed, 0 sealed.**

### BUG-D11 · LOW · Backfill over a misspelled universe reports success
- **Where:** `tools/backfill_outcome_ids.py` `_scene_files()` lines ~271–278 and `main()`.
- **Failure:** `--universe no-such` processes 0 scenes and exits 0. Every other entry point
  refuses a zero-node scope (BR-G19); this tool was never added to
  `test_every_entry_point_refuses_a_zero_node_scope`.
- **Repro:** `test_backfill_refuses_a_universe_that_does_not_exist`.
- **Fix:** if `--universe` names a directory that doesn't exist, or the scene list is empty for
  an explicit `--universe`/`--path`, print the reason and exit 2 (matching `eval_writer.main`).
  Add the tool to the parametrised entry-point test.

---

## Part 2 — Code-read findings (no repro; write the test as part of the fix)

### BUG-D12 · MEDIUM · The release workflow can replace a published wheel
- **Where:** `.github/workflows/release.yml` "Publish release with wheel", `gh release upload
  "$tag" dist/*.whl --clobber`.
- **Failure:** VERSIONING.md says "A release asset is immutable", and names "a force-push during
  a release fix" as the threat. A `workflow_dispatch` run against an existing tag rebuilds from
  whatever commit the tag points at *now*, and `--clobber` overwrites the published wheel. The
  version check passes, because a moved tag keeps the same name. Every spec repo pinned to that
  version then silently installs different validator logic. Re-running the job has the same
  effect.
- **Suggested test:** a `tests/test_ratchets.py` text check that `release.yml` contains no
  `--clobber`.
- **Fix:** drop `--clobber`. `gh release upload` then fails if the asset already exists, which is
  the right outcome, and the "attach a wheel to a tag that has none" use still works.

### BUG-D13 · MEDIUM (unconfirmed) · `cache: pip` may fail the action in a spec repo
- **Where:** `action.yml` step 1, `actions/setup-python@v5` with `cache: pip`.
- **Failure:** with `cache: pip`, setup-python looks for a dependency file (`requirements.txt` /
  `pyproject.toml`) in the checked-out repo, and errors out if none matches. A spec repo is
  markdown plus `.story-complete.toml`, so it has none. If so, the merge gate fails at step 1 in
  every adopting repo. It fails closed (red), so this is an adoption blocker, not a false green.
  The comment's premise is also doubtful: the pip cache keys on those files, and installing a
  local `.whl` gains nothing from it. **Not verified.** No run of this action in a real spec repo
  turned up in the repo or the logs.
- **Suggested test:** run the action once in a scratch spec repo (only `universes/` and a
  workflow).
- **Fix:** remove `cache: pip` and the comment. Alternatively, set
  `cache-dependency-path: ${{ github.action_path }}/pyproject.toml`.

### BUG-D14 · LOW · Action inputs are pasted into shell scripts
- **Where:** `action.yml` "Download pinned engine wheel" and "Validate" (`${{ inputs.universe }}`,
  `${{ inputs.engine-version }}`, `${{ inputs.engine-repo }}` inside `run:`).
- **Failure:** GitHub expands these before bash runs, so a value containing `"; cmd; "` runs as
  code. Today the inputs come from the consuming repo's own workflow file, but a consumer who
  writes `universe: ${{ github.head_ref }}` hands PR authors code execution in a runner that
  holds the engine-read token.
- **Fix:** pass each input through `env:` (`UNIVERSE: ${{ inputs.universe }}`) and reference
  `"$UNIVERSE"` in the script.

### BUG-D15 · INFO ⚑ · The protected-file fence only watches `Edit|Write`
- **Where:** `.claude/settings.json` PreToolUse matcher `"Edit|Write"`.
- **Failure:** a Bash `sed -i ... nsm/meta.schema.yaml` or a `cat > docs/BUSINESS-RULES.md`
  heredoc edits a protected file with no check. Claude Code's own guidance in auto mode
  encourages shell edits for small changes, so this path gets used in practice.
- **⚑ Ruling:** extend the fence to `Bash` (with a heuristic: block a command that names a
  protected path *and* contains a write operator: `>`, `sed -i`, `tee`, `mv`, `cp`, `rm`), or
  accept that the fence covers only the edit tools and say so in BUSINESS-RULES § Protected File
  Fence. A heuristic will have false positives (e.g. `grep ... > /tmp/x` naming the file); the
  git history plus PR review already catch the rest.

---

## Suggested fix order

1. **D01 + D06 + D07 together**: one change to how the two Claude hooks report, three repros.
   Do D01 first. It's the headline: the local tier's main claim is currently false.
2. **D02**: data integrity. Check whether anyone has re-run the backfill since outcomes were
   deleted, using `git log -p --follow` on scenes for `/o` id changes, before trusting existing
   manifests.
3. **D03 + D04 + D08 together**: all three are in `templates/spec-repo/pre-commit`. D04 changes
   the hook's structure (validate an index snapshot), so do it first and fold the other two in.
   Update `tests/test_pre_commit_hook.py` alongside.
4. **D12**: one-line change, high consequence if a tag is ever moved.
5. **D05** after its ⚑ ruling (docs-first sequence).
6. **D09, D11**: small, independent.
7. **D10** after its ⚑ ruling (ADR 0006 entry first).
8. **D13** after one real run confirms it. **D14** any time. **D15** after its ruling.

## Areas not swept (where a second hunt would start)

- `scripts/audit_decision_points.py`, `scripts/derive_path_affects.py`: not read. Nothing in CI
  or the hooks calls them.
- `tools/build_plugin.py` and `plugin/`: not read beyond the CI job (BR-G18 drift check exists).
- `tools/visualize*.py`, `tools/mermaid_graph.py`: swept 2026-09-26; changes since are
  `or []` hardening only.
- `nsm/_pass3_*.py` other than `_pass3_graph.py`: changes since 2026-09-26 were one-line
  hardening. Not re-read.
- `tools/mcp_server.py`: confirmed every caller-supplied path still goes through `confine`. Tool
  logic not re-read.
- No mutation-testing run. The highest-value target for one would be `_canonical.py` plus
  `_pass3_graph.py`'s precondition checks.
- `action.yml` was not executed. D13 and D14 are readings.
- Static scanners not run: they're CI gates, not hunt tools. CI already runs `pip-audit`.
  There's no linter or Semgrep gate in CI. That's an infrastructure gap worth closing; a rule
  banning `.get("pass_threshold", ` would have caught D09.

## Known-not-bugs (do not re-file)

- `nsm/_root.py` `confine()` / `_root_from_config()`: absolute, traversal, empty and non-string
  roots all refused. Correct.
- `nsm-context root --relative-to`: a root outside DIR exits 2; a case or symlink mismatch fails
  closed (exit 2 blocks the commit). Correct.
- `nsm/_header.py` `_milestone_key`: checked `v`, `v0`, `v1.0-`, `Phase-2`, mixed
  numeric/alpha pre-releases. Every comparison stays within one tuple type, so no TypeError.
- `_p3_check_unresolved_contradictions` emitting nothing when `override_contradicts` is None:
  that is a genre profile setting `contradicts_unresolved: suppressed`, which is deliberate.
- BR-I20 (`cross-story.unreachable`) not firing for a one-story universe: the check is gated on
  `continuous` and ≥2 stories by design.
- A scene precondition with a missing source *is* caught (Pass 3 BR-I1 block), even though
  Pass 2 doesn't read `preconditions`. The comment at `_pass3_graph.py` ~3.3
  ("Pass 2 caught the missing reference") is inaccurate, but the outcome is right.
- `continuity_check`'s `answered` dropping `pass/fail` whenever any scene is unknown: deliberate
  (BUG-A01's stated rule).
- `eval_writer`: `_next_index` then `write_text("w")` could overwrite on a same-second
  concurrent run. Separate CI checkouts would hit a git add/add conflict instead, so it's not
  silent. Not filed.
- `eval_writer` `round(pass_rate, 4)` before comparing: a wrong pass needs 20,000+ judged
  outcomes in one scene. Not reachable.
- Repo CI `validate.yml` `... | tee` step: `shell: bash` on GitHub runs with `-eo pipefail`, so
  the exit code isn't masked.

## Bookkeeping for the fix session

- Fix on new branches off `main`, or on this branch. Never on `main`. PR per CLAUDE.md.
- Un-gate each repro as its bug is fixed. The three pre-commit repros live beside
  `tests/test_pre_commit_hook.py` and can move into it once un-gated.
- Both hook copies (`.claude/hooks/validate_node.py`,
  `templates/spec-repo/.claude/hooks/validate_node.py`) must stay identical. Fix both.
  `protect_files.py` is in its own PROTECTED list, so editing it needs Marc's explicit approval.
- D05 needs a BUSINESS-RULES row plus a self-model update. D10 needs an ADR 0006 entry. Neither
  needs a schema version bump.
- **⚑ rulings needed:** D05 (block or warn), D10 (accept as an ADR 0006 correction), D15
  (extend the fence to Bash, or document its limit).
