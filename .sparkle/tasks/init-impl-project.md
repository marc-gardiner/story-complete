---
slug: init-impl-project
feature: init-impl-project
status: COMPLETE
---

# init-impl-project: Implementation project scaffolding script

**Status**: COMPLETE
**Closed out**: .sparkle/completed/init-impl-project-closeout.md
**Completed**: 2026-11-13
**PR Created**: YES
**PR URL**: https://github.com/marc-gardiner/story-complete/pull/198
**Roadmap**: init-impl-project
**Branch**: feat/init-impl-project
**Worktree**: ~/sparkle-wt/story-complete/feat-init-impl-project

## Task Description

**Goal (Scout graph):** `python tools/init_impl_project.py --universe <name> --output <dir>` writes story-spec/context.md and story-spec/universe.json, installs templates/CLAUDE.md when absent, and the docs and self-model describe the tool.

**Feature:** init-impl-project (Implementation project scaffolding). One command sets up an implementation project against a validated universe: it writes the spec export (`story-spec/context.md`, the authoring view, and `story-spec/universe.json`, every node and edge) and installs `templates/CLAUDE.md` when the project has none. It replaces the manual steps in `docs/SETUP.md` § "Starting an Implementation Project" and closes the ROADMAP item under Ecosystem Integrations › Implementation Project Templates. Design: `.sparkle/design/init-impl-project-design.md`.

**Covers (all of the feature's success criteria):**
- SC-1: `python tools/init_impl_project.py --universe <name> --output <dir>` creates `<dir>/story-spec/context.md` (authoring export) and `<dir>/story-spec/universe.json` (every node and edge) and exits 0
- SC-2: The same run puts `templates/CLAUDE.md` at `<dir>/CLAUDE.md`, byte-for-byte, when no CLAUDE.md is there
- SC-3: When `<dir>/CLAUDE.md` already exists it is left unchanged, story-spec/ is still rewritten, and the output says the file was kept
- SC-4: An unknown universe or an unresolvable universe root exits non-zero with the engine's message and creates no file or folder under `<dir>`
- SC-5: `templates/CLAUDE.md` says what each story-spec/ file holds — node IDs and Expected Outcomes in universe.json, character state and gaps in context.md
- SC-6: `docs/SETUP.md` § "Starting an Implementation Project" shows the one command in place of the manual export and copy steps; the ROADMAP item is removed and CHANGELOG records the tool
- SC-7: The self-model has `scene.implementation-project-initialized`, and `nsm-validate` on universes/story-complete gives no new ERROR and no higher WARN count

**Files (Scout graph):** tools/init_impl_project.py (new), tests/test_init_impl_project.py (new), templates/CLAUDE.md, docs/SETUP.md, docs/ROADMAP.md, docs/CHANGELOG.md, universes/story-complete/scenes/scene.implementation-project-initialized.md (new), universes/story-complete/objects/object.authoring-context.md, universes/story-complete/README.md

**Graph entry:** type feat; blocked_by none; steps [spec, build, tests-first, verifier, standards, adversarial, verify, close], dropped none; model sonnet, effort high; est 150000 tokens (measured 132208, 63 dependents, 15 covering tests); design_questions 0.

## Specification

**Work Item Type**: End-User Feature
**Primary Persona**: The Spec Author / developer early adopter (profile § Personas: "Audience 1, Developers: the CLI plus reference universes"; the self-model's `character.spec-author`, "comfortable running CLI tools"). Goal: start an implementation project against a validated universe in one step, with a `CLAUDE.md` that tells sessions the truth about the files it points at.
**Design Exploration Needed**: No. The approved design (`.sparkle/design/init-impl-project-design.md`, on `sparkle/admin`) settles approach, shape, data flow, errors and docs.

### Invocation Method
- **Location**: the command line, at the root of a Story Complete checkout (the same place every other repo-run tool runs from; profile § Commands › Run).
- **Element**: `python tools/init_impl_project.py --universe <name> --output <dir>`. New file `tools/init_impl_project.py` (underscore, like `nsm_context.py` / `serialize.py`). No console script, no `pyproject.toml` change. Both flags required; no `--path`, `--format` or other flag.
- **Visibility**: documented in `docs/SETUP.md` § "Starting an Implementation Project"; `--help` lists both flags.
- **Navigation**: clone → `pip install -r requirements-dev.txt` → `python nsm/validate.py --universe <name>` → run the command.
- **Shape**: `main()` (argparse) calls `init_project(universe_name: str, output_dir: Path) -> int`; `main()` exits with that int. Tests call `init_project` directly.
- **Script entry**: the file starts with the same `if __package__ in (None, ""):` runpy re-entry block as `tools/nsm_context.py:36-43` and `tools/serialize.py:30-37`, so `python tools/init_impl_project.py` can import `tools.nsm_context` and `tools.serialize` as a package.
- **Confidence**: HIGH. The design fixes the command, and the pattern is copied from two existing tools.

### Done when
- **User sees** (stdout, in this order):
  1. `<name>: context exported -> <dir>/story-spec/context.md (<n> KB)` (printed by `export_context`, `tools/nsm_context.py:907`)
  2. `<name>: <N> nodes, <M> edges -> <dir>/story-spec/universe.json (<n> KB) [JSON valid]` (printed by `serialize_universe`, `tools/serialize.py:374`)
  3. either `CLAUDE.md written -> <dir>/CLAUDE.md` or `CLAUDE.md exists, left unchanged`
- **Verifiable at**: `<dir>/story-spec/context.md`, `<dir>/story-spec/universe.json`, `<dir>/CLAUDE.md`; exit code 0.
- **Data persisted**: files on disk only. `context.md` = `export_context(universe_dir, name, fmt="md", output=<dir>/story-spec/context.md)`; `universe.json` = `serialize_universe(universe_dir, name, output=<dir>/story-spec/universe.json)` (defaults: JSON, indented, no slice, no template resolution); `CLAUDE.md` = `shutil.copyfile(<repo>/templates/CLAUDE.md, <dir>/CLAUDE.md)`, only when absent. The template path comes from the tool's own location (`Path(__file__).resolve().parent.parent / "templates" / "CLAUDE.md"`), not from the current directory.
- **Observable within**: immediate (synchronous; a few seconds even for curse-of-strahd).

**Order of operations (from the design; this order is what SC-4 depends on):**
1. `resolve_universes_dir()` (`nsm/_root.py:169`, re-exported by `nsm._common`), called inside `init_project`, not taken from `tools.nsm_context.UNIVERSES`, which was resolved at import time from whatever the current directory was then. On `UniverseRootError`: print `Error: <exc>` to stderr, return 2. This is the same format as `nsm/_root.resolve_root_or_exit`.
2. `universe_dir = root / universe_name`; if it is not a directory, print `Error: universe directory not found: <universe_dir>` to stderr (the engine's wording, `tools/nsm_context.py:875`) and return 1.
3. Only now: `(<dir>/story-spec).mkdir(parents=True, exist_ok=True)`. This creates `<dir>` when it is missing. It must run before `serialize_universe`, which does not create its output's parent directory (`tools/serialize.py:353`).
4. `export_context(...)`, then `serialize_universe(...)`, then the CLAUDE.md copy-or-keep.

`story-spec/` is always rewritten. An existing `CLAUDE.md` is never overwritten. The tool runs no validator.

### Acceptance Criteria

#### AC-ENTRY-1: The command is discoverable and refuses an incomplete call
**Priority**: MUST
**Given** a Story Complete checkout with the new tool
**When** the developer runs `python tools/init_impl_project.py --help`, and separately runs it with `--universe` or `--output` missing
**Then** `--help` exits 0 and names both `--universe` and `--output`; a call missing either flag exits non-zero with argparse's usage message, and writes nothing (the output folder, if named, is not created)

#### AC-HAPPY-1: A fresh project gets both spec files and the template
**Priority**: MUST
**Given** `--output <tmp>/impl` where `<tmp>/impl` does not exist, and the universe `three-pigs`
**When** `init_project("three-pigs", <tmp>/impl)` runs (and, separately, the script runs as a subprocess with the same arguments)
**Then** it returns / exits 0; `<tmp>/impl/story-spec/context.md` and `<tmp>/impl/story-spec/universe.json` exist and are non-empty; `<tmp>/impl/CLAUDE.md` has exactly the same bytes as `templates/CLAUDE.md` (compare `read_bytes()`); stdout holds the three lines in § Done when, in order, with `CLAUDE.md written -> ` as the third (SC-1, SC-2)

#### AC-HAPPY-2: An existing CLAUDE.md is kept and story-spec/ is still written
**Priority**: MUST
**Given** `<dir>/CLAUDE.md` already exists with project-specific content (for example the text `# my project`)
**When** `init_project` runs against it
**Then** it returns 0; `<dir>/CLAUDE.md` has the same bytes it had before (and its mtime is unchanged); both `story-spec/` files are written; stdout contains `CLAUDE.md exists, left unchanged` and does not contain `CLAUDE.md written` (SC-3)

#### AC-HAPPY-3: A re-run refreshes the spec export
**Priority**: MUST
**Given** a project the tool already set up, where `story-spec/context.md` and `story-spec/universe.json` have been overwritten with a sentinel string (standing in for a stale export)
**When** `init_project` runs again with the same arguments
**Then** it returns 0; neither file contains the sentinel; `context.md` starts with `# NSM Authoring Context` again and `universe.json` parses as JSON; `CLAUDE.md`, installed by the first run, is reported as kept, not rewritten (SC-3; SETUP's "re-export when the spec changes")

#### AC-HAPPY-4: An existing output folder with unrelated content is left alone
**Priority**: SHOULD
**Given** `<dir>` exists and already holds other files (for example `<dir>/src/app.py`)
**When** `init_project` runs
**Then** it returns 0; the unrelated files are byte-for-byte unchanged; only `story-spec/context.md`, `story-spec/universe.json` and (when it was absent) `CLAUDE.md` are added

#### AC-ERROR-1: An unknown universe fails before any write
**Priority**: MUST
**Given** a universe name that is not a directory under the resolved root (for example `no-such-universe`), and an output path `<tmp>/impl` that does not exist yet
**When** `init_project("no-such-universe", <tmp>/impl)` runs (and, separately, the script as a subprocess)
**Then** it returns / exits 1; stderr contains `Error: universe directory not found:` and the path it looked at; `Traceback` is not in stderr; `<tmp>/impl` does not exist afterwards. A second case with an existing, empty `<tmp>/impl` leaves it empty: no `story-spec/`, no `CLAUDE.md` (SC-4)

#### AC-ERROR-2: An unresolvable universe root fails with exit 2 before any write
**Priority**: MUST
**Given** the current directory is a temporary repo whose `.story-complete.toml` declares `universes_root = "does-not-exist"` (the `_repo(...)` helper pattern in `tests/test_universes_root_config.py`, with `monkeypatch.chdir` for the in-process call and `cwd=` for the subprocess)
**When** the tool runs with any `--universe` and an `--output` that does not exist
**Then** it returns / exits 2; stderr starts `Error: ` and carries the `UniverseRootError` message (it names `universes_root`); `Traceback` is not in stderr; the output folder does not exist afterwards (SC-4; BR-G12 reserves 2 for "the root could not be resolved")

#### AC-VERIFY-1: The two story-spec files hold the real exports, not a summary of them
**Priority**: MUST
**Given** a run of the tool on `three-pigs`
**When** the outputs are compared with the engine
**Then** the `id` set of `universe.json`'s `nodes` array equals the set of node IDs `nsm._node_io.load_nodes(universes/three-pigs)` returns, `universe.json`'s `edges` array is non-empty, and every node's `sections` dict carries the scene prose (a scene node has `expected_outcomes`); `context.md` contains the four authoring-context section headings that `export_context` writes (character state continuity, satisfiable world state, graph gaps, schema quick reference). This catches a tool that writes the wrong export into either file, or one export into both. (SC-1)

#### AC-VERIFY-2: The template says what each story-spec file holds
**Priority**: MUST
**Given** `templates/CLAUDE.md` after the change
**When** a reviewer reads it
**Then** it names both files and what is in each: `story-spec/universe.json` holds every node (IDs, headers, prose sections including each scene's `## Expected Outcomes`) and every edge; `story-spec/context.md` holds the authoring view (character state continuity, satisfiable world state, graph gaps, schema quick reference). No line still says `context.md` holds "all nodes, all connections" (today's line 5). "Invent node IDs that do not exist in …" (line 116) and the "Implementing a feature" read order (line 70) point at `universe.json` for node detail. The template still has no user-fillable placeholders. `python tools/build_plugin.py --check` still passes; the template is not a plugin source. (SC-5)

#### AC-VERIFY-3: SETUP shows the one command instead of the manual steps
**Priority**: MUST
**Given** `docs/SETUP.md` § "Starting an Implementation Project" after the change
**When** a reviewer reads it
**Then** today's Step 1 (`nsm_context.py export …`) and Step 2 (`cp templates/CLAUDE.md …`) are replaced by one step showing `python tools/init_impl_project.py --universe {universe-name} --output path/to/impl-project`, plus one or two sentences on what it writes (both `story-spec/` files; `CLAUDE.md` only when absent; exit 2 for a root error, exit 1 for an unknown universe). The wrong claim that `context.md` is "all nodes, all connections" is gone. The conventions table gains a `story-spec/universe.json` row. The "re-export" step tells the reader to re-run the same command, and says that `CLAUDE.md` is kept. The steps are renumbered with no gaps. (SC-6)

#### AC-VERIFY-4: The ROADMAP item moves to the CHANGELOG
**Priority**: MUST
**Given** `docs/ROADMAP.md` and `docs/CHANGELOG.md` after the change
**When** a reviewer reads them
**Then** `docs/ROADMAP.md` no longer has the `### Implementation Project Templates` heading, its `tools/init-impl-project.py` item, or the `---` separator that followed them (lines 706-712 today), so `### OpenSpec` follows the Ecosystem Integrations intro. `docs/CHANGELOG.md` has a new top entry `## [Unreleased — <short title>] — <date>`, following the existing heading pattern, with an `### Added` bullet naming `tools/init_impl_project.py` (underscore) and what it writes. It notes that the ROADMAP item spelled it `init-impl-project.py`, and it has a `### Changed` bullet for the `templates/CLAUDE.md` and `docs/SETUP.md` corrections. The ROADMAP keeps no `[x]` item. (SC-6)

#### AC-VERIFY-5: The self-model describes the capability
**Priority**: MUST
**Given** `universes/story-complete/` after the change
**When** a reviewer reads it
**Then** the new file `scenes/scene.implementation-project-initialized.md` exists with, in its header: `status: active`, `primary_character: character.spec-author`, `object: object.authoring-context`, a `location` that exists (recommended: `location.serialized-output`, the "acquisition" location where the spec is picked up for downstream use; `location.authoring-environment`, the predecessor's location, is the fallback), `scene_type`, `pass_threshold`, `prominence`, one typed precondition (recommended: `{source: object.nsm-validator, outcome: validation-passed}`, the predecessor's), at least one `world_change` entry (recommended id `implementation-project-initialized`), the tags `story-complete`, `product-governance` and `happy-path`, `expected_outcomes` with stable ids `scene.implementation-project-initialized/o1`…`oN` covering SC-1 to SC-4, and `connections.follows_from: ["scene.authoring-context-exported"]` and `rules_in_effect: ["rule.determinism-boundary"]`. Its prose has `## Setup`, `## The Interaction`, `## Expected Outcomes` (same items as the header), `## When It Goes Wrong` (at least: unknown universe; broken root config; a customised CLAUDE.md the user expected to be refreshed; implementation sessions run against a stale `story-spec/`), `## World Change` and `## Connections`. No technology names outside tool paths and commands, which the existing scenes already use. `object.authoring-context.md` lists the new scene in `connections.scenes` and in its `## Connections` prose. `README.md`'s scene tree lists `scene.implementation-project-initialized.md (active)`. The header fields are checked against `nsm/meta.schema.yaml` § `scene` (line 796); no `nsm/meta.*.yaml` file changes. (SC-7)

#### AC-VERIFY-6: The self-model and the whole suite stay green against the recorded baseline
**Priority**: MUST
**Given** the baseline recorded below, before any change
**When** `python nsm/validate.py --universe story-complete`, `python nsm/validate.py --test`, `python -m pytest tests/ -q`, `python tools/nsm_context.py guide --check` and `python tools/build_plugin.py --check` run after the change
**Then** the validator exits 0 with 0 ERROR/BLOCK findings and at most 14 WARN findings, and Pass 4 still passes. `--test` passes; `test.golden-story-complete` compares its warnings and informs as an exact multiset, so the target is a new scene that adds **no finding at any severity**. If an INFORM cannot be avoided, `nsm/test/test.golden-story-complete/expected.yaml` (not a protected file) is updated in the same PR with the reason. The `tests/test_continuity_plan.py` self-model checks pass: the new scene is covered, all its outcomes are traceable, and no `{{` is left unresolved. The pytest suite passes apart from the known failure `tests/test_mcp_server.py::test_get_schema_refuses_a_traversal_out_of_nsm` (profile § Known Failures). The two `--check` commands pass. (SC-7)

**Baseline (recorded 2026-11-13 at worktree HEAD `20bb9b5`, before any change):** `python nsm/validate.py --universe story-complete` exits 0. Pass 1 PASS, Pass 2 PASS, Pass 3 WARN, Pass 4 PASS, Overall WARN. **ERROR/BLOCK: 0. WARN: 14** (7 INVEST I `follows_from`, 4 INVEST T `coverage_role`, 1 SPIDR 2-dimension on `story.validation-driven-iteration`, and 3 BR-I6 "no adversarial scene" on `object.authoring-context`, `object.execution-connectors` and `object.llm-authoring-layer`). INFO: 32. The BR-I6 WARN on `object.authoring-context` stays. The new scene is a happy-path scene; making it adversarial would remove a golden-fixture warning and break `--test`.

#### AC-VERIFY-7: The tool composes the engine and changes nothing else
**Priority**: MUST
**Given** the diff for this task
**When** a reviewer reads it
**Then** `tools/nsm_context.py`, `tools/serialize.py`, `pyproject.toml`, every `nsm/meta.*.yaml`, `docs/PRINCIPLES.md` and `docs/BUSINESS-RULES.md` are unchanged. The new tool imports `export_context`, `serialize_universe` and `resolve_universes_dir`/`UniverseRootError` and calls them in-process (no `subprocess`). It makes no network or model call (rule.determinism-boundary). It does not run the validator.

### Scope Boundaries
- **In scope**: `tools/init_impl_project.py` (new); `tests/test_init_impl_project.py` (new); the `templates/CLAUDE.md` correction; `docs/SETUP.md` § "Starting an Implementation Project"; the ROADMAP removal and CHANGELOG entry; the self-model scene, the `object.authoring-context` connection, and the README tree line. The new tool SHOULD carry the same copyright/SPDX header as `tools/nsm_context.py`; `docs/LICENSING.md` line 14 puts `tools/*.py` under PolyForm Internal Use.
- **Out of scope**: running the validator inside the tool; any change to `nsm_context.py` or `serialize.py`; `--path`, `--format`, `--force` or other flags; a console script or packaging `templates/` as package data; overwriting or merging an existing `CLAUDE.md`; git operations in `<dir>`; a new BR, fixture, or schema change. These edge cases keep the engine's own behaviour, and no AC covers them:
  - A universe directory that exists but holds no node files: `export_context` prints `Error: no nodes found` and raises `SystemExit(1)` after `story-spec/` has been created. SC-4 covers only an unknown universe and an unresolvable root.
  - An `--output` path that is an existing file: `mkdir` raises.
  - A `--universe` value with `..` in it: resolved the same way `nsm-context export --universe` does.
  - Running outside a Story Complete checkout, where `templates/CLAUDE.md` is absent: the tool is repo-run only.
- **Dependencies**: `tools.nsm_context.export_context` (`tools/nsm_context.py:862`), `tools.serialize.serialize_universe` (`tools/serialize.py:333`), `nsm._root.resolve_universes_dir` / `UniverseRootError` (`nsm/_root.py:169`, also exported from `nsm._common`), `templates/CLAUDE.md`, and the reference universe `universes/three-pigs/` for tests.
- **NFR implications** (from `.sparkle/quality.md` and the registry defaults; quality.md raises nothing, so no dimension block is required):
  - `functional-correctness`, enforce (threshold yes): the ACs above.
  - `regression-safety`, enforce (threshold 0): the full suite and fixture corpus stay green (AC-VERIFY-6).
  - `fault-tolerance`, enforce (threshold 0): both failures are checked before the first write, and neither prints a traceback (AC-ERROR-1/2).
  - `observability` / `operability`, enforce (threshold 0): one stdout line per artefact; errors on stderr with distinct exit codes 1 and 2.
  - `code-security`, enforce (threshold 0): local CLI; the tool writes only under the `<dir>` the user names, and copies one file from inside the repo.
  - `documentation-accuracy`, enforce (threshold 0): AC-VERIFY-2/3/4/5.
  - `structure-drift`, enforce (threshold 0): new tool in `tools/`, test in `tests/test_<module>.py` (profile § Layout).
  - `test-effectiveness` / `process-integrity`, enforce: standard build gates.
  - `readability-complexity`, `code-smells`, `testability`, `naming-glossary`: advise.
  - `latency`: `off` in quality.md, so not covered, and no AC-PERF block is written.
  - `privacy`: `off`, so not covered.
  - `api-security` / `llm-security`: enforced but not touched; the tool has no API or model surface.

### Design Exploration Needed
No. Both self-model choices the draft left open were settled at spec approval (2026-11-13, option A): see Design Decisions. Each must keep the AC-VERIFY-6 zero-new-findings target.

## Test Strategy

### Approach
- **Seams under test**:
  1. `init_project(universe_name, output_dir) -> int`, the public function. A test here catches wrong files, wrong content, overwrite of `CLAUDE.md`, writes before the pre-checks, and wrong return codes. It misses argparse wiring and the script's runpy entry.
  2. `python tools/init_impl_project.py …` as a subprocess (the `_nsm_context_root` pattern, `tests/test_universes_root_config.py:365`). A test here catches the runpy entry, the exit codes as the shell sees them, and stdout/stderr content. It misses nothing the user sees, but it is slower, so keep it to the happy path, the two error paths and `--help`.
  3. The self-model, through `python nsm/validate.py --universe story-complete` / `--test` and `tests/test_continuity_plan.py`. This catches scene schema or traceability drift. It misses prose accuracy, which is left to review (AC-VERIFY-5).
- Real universe, not a synthetic one: use `universes/three-pigs` (small, golden-fixtured), skipped when the corpus is absent (`pytestmark = skipif`, as `tests/test_nsm_context.py:28`).
- Each test that asserts a scene outcome carries `@pytest.mark.scene("scene.implementation-project-initialized", asserts=[".../oN"], kind="happy-path", nfr_checks=["rule.determinism-boundary"])`, the convention in `tests/test_nsm_context.py:45`.
- **Target test count**: about 10 (AC-ENTRY-1: 1; AC-HAPPY-1 to 4: 5, counting the subprocess happy path; AC-ERROR-1/2: 4, in-process and subprocess; AC-VERIFY-1: 1).

### File Organization
- `tests/test_init_impl_project.py`, one file, using `tmp_path`, `capsys` and `monkeypatch.chdir` for the root-error case. Helpers stay local to the file (profile § Testing: "Helpers are per file").

### What NOT to Test
- What `export_context` and `serialize_universe` already pin in `tests/test_nsm_context.py` / `tests/test_serialize.py` (section completeness, JSON validity, edge building). AC-VERIFY-1 only proves the right export landed in the right file.
- `universe.json` byte equality across runs: `generated_at` is wall-clock.
- The docs ACs (AC-VERIFY-2/3/4): review, not unit tests. The only automated check is `build_plugin.py --check`.

### Per-Phase Test Guidance
- **Phase 1, tool first**: write the AC-ERROR-1/2 tests first and assert the output path does not exist afterwards. A pre-check placed after `mkdir` must fail them. Then write AC-HAPPY-1 to 4 and AC-VERIFY-1. Compare the template with `read_bytes()`, not text, so a newline translation on Windows is caught.
- **Phase 1, then docs and self-model**: run `python nsm/validate.py --universe story-complete` and compare against the baseline (0 ERROR, 14 WARN, 32 INFO). Then run `--test` and the `test_continuity_plan.py` self-model tests, then the Full Suite.

## Implementation Roadmap

### New Source Files (pin path + extension)
- [ ] `tools/init_impl_project.py` — the tool: `main()` and `init_project(universe_name, output_dir) -> int` (profile § Layout: tools/ new files are `py`)
- [ ] `tests/test_init_impl_project.py` — its tests (profile § Layout: tests/ `test_<module>.py`)
- [ ] `universes/story-complete/scenes/scene.implementation-project-initialized.md` — the self-model scene (profile § Layout: universes/ new files are `md`, JSON header)
- [ ] extend `templates/CLAUDE.md` — say what each story-spec/ file holds (SC-5)
- [ ] extend `docs/SETUP.md` — § "Starting an Implementation Project": the one command, plus a universe.json row in the conventions table (SC-6)
- [ ] extend `docs/ROADMAP.md` — remove the Implementation Project Templates item and its heading (SC-6)
- [ ] extend `docs/CHANGELOG.md` — record the tool under Added (SC-6)
- [ ] extend `universes/story-complete/objects/object.authoring-context.md` — add the new scene to `scenes` (SC-7)
- [ ] extend `universes/story-complete/README.md` — add the scene to the tree (SC-7)

Not in Scout's list, and touched only if unavoidable: `nsm/test/test.golden-story-complete/expected.yaml`. The golden fixture compares the self-model's WARN and INFORM findings exactly, so a scene that adds any finding breaks `validate.py --test`. The target is a scene that adds none (AC-VERIFY-6). If one cannot be avoided, the build stops and reports it before editing the fixture, because it would be a file Scout did not measure.

### Phases
- [x] Phase 1: the tool and its tests (AC-ENTRY-1, AC-HAPPY-1..4, AC-ERROR-1..2, AC-VERIFY-1, AC-VERIFY-7), then the template, SETUP, ROADMAP and CHANGELOG (AC-VERIFY-2..4), then the self-model scene, object and README (AC-VERIFY-5), then the baseline comparison and Full Suite (AC-VERIFY-6). It ends with the whole entry-to-success flow working: the command run on three-pigs writes both files and the template.

## Design Decisions

- [x] Architecture design → decided at spec approval (2026-11-13, option A): the scene's `location` is `location.serialized-output`. No validator check reads `objects_present`; `location.authoring-environment` was the alternative.
- [x] Architecture design → decided at spec approval (2026-11-13, option A): the scene's typed precondition is `{source: object.nsm-validator, outcome: validation-passed}`, the same as its predecessor `scene.authoring-context-exported`.

---

## Trust Ledger

**Test Results**: 31 tests in tests/test_init_impl_project.py; full suite 949 passing (adversarial run 3)
**Standards Check**: PASS

```yaml
- phase: 1
  verifier: {tests: 125/125, build: pass, lint: n/a, spec: pass-with-warnings, preexisting_failures: 0}
  standards: {rule_violations_fixed: 0, deferred_upgrades: 0, llm_surface: no}
  adversarial:
    techniques_resolved: "mutation, edge-case: always; fault-injection: tools/init_impl_project.py (\"raise\": raise SystemExit(0)); contract: not run — the task file names no service boundary, and no changed production file is a client, adapter, gateway or interface schema; characterization: not run — Technology work-item type does not exist yet (Phase 60)"
    techniques_run: [mutation, edge-case, fault-injection]
    mutation: "29/35 killed on phase diff"   # hand-made variants over 3 runs (mutmut not installed); of the 6 left, 3 are equivalent and 2 sit on an unreachable line
    survivors: ["tools/init_impl_project.py:36 — raise SystemExit(0) is unreachable (main() always raises), so no test can tell it changed", "tools/init_impl_project.py:79 — claude_md.exists() vs is_file(): no test covers a CLAUDE.md that is a directory"]
    adversarial_tests_kept: 9
    adversarial_tests_discarded: 1
    defects_found: 2   # --universe "" / "." exported every universe (fix iter 1); Windows "three-pigs " left empty folders (fix iter 2)
    guard: pass
  deliberately_not_tested: ["What export_context and serialize_universe already pin elsewhere", "Byte equality of universe.json across runs (generated_at is wall-clock)", "The docs ACs AC-VERIFY-2/3/4, left to review", "An output path that is a file, and OSError after the pre-checks (standards Major, open)", "A universe directory that is a link pointing outside the root is refused by design"]
  doc_mismatch: ["docs/ROADMAP.md (Implementation Project Templates) named the tool tools/init-impl-project.py; the code convention is underscores (nsm_context.py, serialize.py); followed the code, and the CHANGELOG entry notes the correction"]
  quality:   # dimension | mode | checker | measured | threshold | result
    - functional-correctness | enforce | agents/build-tdd-agent.md | yes | yes | pass
    - functional-completeness | enforce | context/lenses/functional-completeness.md | - | 0 | skipped — journey: no journey design: no .sparkle/design/init-impl-project-*-user-journey.md
    - regression-safety | enforce | agents/build-verifier-agent.md | 0 | 0 | pass
    - latency | off | scripts/latency-apdex.sh | - | 0.85 | not covered — off in quality.md
    - resource-use | enforce | context/lenses/resource-use.md | 0 | 0 | pass
    - fault-tolerance | enforce | context/lenses/fault-tolerance.md | 0 | 0 | pass
    - observability | enforce | context/lenses/observability.md | - | 0 | skipped — the change touches no service code
    - operability | enforce | context/lenses/operability.md | 0 | 0 | pass
    - code-security | enforce | context/lenses/code-security.md | 0 | 0 | pass
    - api-security | enforce | context/lenses/api-security.md | - | 0 | skipped — api: api-surface: no — 13 changed file(s) checked; none is an interface schema; the task file flags no REST or GraphQL API
    - llm-security | enforce | context/lenses/llm-security.md | - | 0 | skipped — llm: llm-surface: no — 2 files checked, 11 skipped as docs, 0 not found; no LLM or agent SDK import, LLM endpoint or tool-calling loop; the task file does not declare LLM Integration: Yes
    - privacy | off | none | - | - | not covered — off in quality.md
    - readability-complexity | advise | scripts/structure-scan.sh | 0 | 0 | pass
    - structure-drift | enforce | context/lenses/structure-drift.md | 0 | 0 | pass
    - code-smells | advise | context/lenses/code-smells.md | 1 | 0 | fail
    - testability | advise | scripts/testability-scan.sh | 0 | 0 | pass
    - documentation-accuracy | enforce | scripts/doc-accuracy.sh | 25 | 0 | fail
    - naming-glossary | advise | scripts/glossary-lint.sh | - | 0 | skipped — no glossary built: main has no .sparkle/c4/c4-glossary.md
    - test-effectiveness | enforce | scripts/adversarial-guard.sh | yes | yes | pass
    - process-integrity | enforce | scripts/commit-guard.sh | yes | yes | pass
  quality_off_by_default: 33
  phase_gate: {verdict: approved, by: human, at: 2026-11-13T20:36:57Z}
```

