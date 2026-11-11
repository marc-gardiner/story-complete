# Engineering Standards

This file documents how code is written and how tests are written and run in this project. It is the single home for guiding principles, code organization conventions, and everything about testing — agents validate their work against it.

## Guiding Principles

<!--
  These principles govern ALL architectural and implementation decisions.
  Agents MUST validate their work against these principles.
  Deviations require explicit justification in a design decision document
  with a trade-off analysis referencing the specific principle being overridden.
-->

| Principle | Description |
|-----------|-------------|
| Enforcement over persuasion | The typed graph is the authority. When generated output overrides the spine, the result must be a deterministic graph violation the validator catches (`CLAUDE.md` § The Enforcement Principle). |
| Determinism boundary | No LLM call outside a reasoning module registered in `nsm/meta.reasoning-modules.yaml`. The parser, integrity checker, serializer and coverage tools are always deterministic (Rule 1, `docs/decisions/0001`). |
| Scenes are the fixtures | A scene's `## Setup` is the fixture, `## Expected Outcomes` the assertions, `## When It Goes Wrong` the adversarial set. Never a separate fixture file (Rule 2). |
| Rules govern objects | Rule nodes declare `applies_to`; constraints are never inlined in object nodes (Rule 3). |
| Contradictions block merge | A `contradicts` edge merge-blocks both nodes until resolved and documented (Rule 4). |
| Meta files are the schema source of truth | Never infer a schema from an example; the engine reads its rules from `nsm/meta.*.yaml` at run time (Rule 5). |
| World changes must be satisfiable | Every precondition must be producible by an upstream `world_change` (Rule 6). |
| Graph flatness | Prefer `condition.` world-state nodes over permutative branching (Rule 7, the Tarokka pattern). |
| Docs → schema → validator → universes | For any validator capability change: `docs/BUSINESS-RULES.md` → self-model `universes/story-complete/` → `nsm/meta.*.yaml` → fixture in `nsm/test/` → implementation in `nsm/_pass*.py`. Fixture before code. |
| Self-model currency | `universes/story-complete/` must describe every shipped capability, updated in the same PR. |
| Absence is not approval | A missing or unresolvable thing fails loudly: CORPUS `fixture_count` (BR-G19), unresolved Pass 4 subject (BR-A1), a missing declared root exits 2 (BR-G12) (`docs/decisions/0002`). |
| INFORM does not colour the result | Only `block` fails and `warn` warns; `info` prints but never changes the result (BR-G14, `docs/decisions/0003`). |
| Local-first, no network | Passes 1–4 are stdlib + PyYAML only; the MCP server is stdio only; the Action validates in-runner. |
| Drift guards on generated artefacts | Generated files are checked against their sources: authoring guide (BR-G10), gate specs vs code (BR-G11), enum registries (BR-G13), plugin build (BR-G18). |

## Code Organization Patterns

<!--
  This section records SOURCE-file conventions so an agent never has to *infer*
  a new file's language or extension at build time. It is the authoritative
  anchor: when a new file is created, its extension is resolved from the table
  below, NOT from whichever file happens to sit next to it.
  Resolve "what extension?" CATEGORICALLY (dominant extension of the target
  directory / file role), never SPATIALLY (an adjacent file of a different role).
-->

### Source Language & Default Extensions
- **Primary language**: Python 3.11+ — `.py`. Specs are `.md` nodes with a fenced JSON header; schemas and registries are `.yaml`.
- **`.js`/`.jsx` permitted?**: Not applicable — no JavaScript in the engine. The only HTML is the two visualizer templates in `tools/`.
- **Type-checking enforced**: No. Type hints are used informally (`list[Issue]`, `Optional`, dataclasses); no mypy/pyright/ruff in CI.

### File Extension by Directory / Role

| Directory / Role | Extension | Notes |
|------------------|-----------|-------|
| `nsm/` (engine) | `.py` | Private modules `_<name>.py`; schema/gate registries are `meta.*.yaml` |
| `nsm/test/test.<property>/` | `.md` + `expected.yaml` | Minimal node files plus one `expected.yaml`; golden fixtures point at a live universe |
| `tools/` | `.py` | argparse CLIs; `.html` only for visualizer templates |
| `tests/` | `.py` | `test_<module>.py`; golden data in `tests/golden/*.json` |
| `scripts/` | `.py` | One-off audits |
| `universes/<name>/<type>/` | `.md` | `{prefix}.{kebab-case}.md`; prefix must match the folder |
| `universes/<name>/` registries | `.yaml` | `valid-tags.yaml`, `canonical-glossary.yaml` |
| `docs/` | `.md` | ADRs in `docs/decisions/NNNN-*.md` |
| `.github/workflows/` | `.yml` | |
| `.claude/hooks/` | `.py` | |

> If a directory has a mixed history, the binding extension is the **dominant
> extension of that directory** (`git ls-files <dir> | extension-mode`), regardless
> of any single adjacent file. Pin new files explicitly in the plan/design
> file-tree so this is never a build-time guess.

### Module Structure
- **New engine module**: `nsm/_<name>.py`, opening with a shebang and the header `# Copyright (c) 2026 Marc Gardiner.` / `# SPDX-License-Identifier: LicenseRef-PolyForm-Internal-Use-1.0.0`, then a docstring citing BR and BUG IDs. Relative imports (`from ._node_io import Issue, NodeFile`).
- **New check**: a `_p3_check_*(graph, ..., issues)` function that appends `Issue(node_id, pass_num, field, severity, reason)`, registered in its registry tuple (`PASS1_CHECKS`, `PASS3_CHECKS`, `_PASSES` in `nsm/validate.py`). Severities come from YAML via `gate_severity`, not hard-coded.
- **New tool**: `tools/<name>.py` with an argparse `main()` and the `runpy` re-entry shim (`if __package__ in (None, ""): ...`); console scripts go in `pyproject.toml [project.scripts]`.
- **Comments** explain the *why* and cite BR-xx / BUG-xx IDs.
- **Commits**: `type(scope): message` — types feat, fix, refactor, risk, test; scopes character, scene, story, rule, validator, meta, fixture.

## Testing Patterns

### Test Organization
- **Test location**: Separate directories, two corpora:
  1. `nsm/test/test.<property>/` — deterministic validator regression fixtures (133), run by `python nsm/validate.py --test`; index in `nsm/test/README.md`; `nsm/test/CORPUS.yaml` pins `fixture_count` and `schema_version`
  2. `tests/` — pytest unit, integration and drift suite (49 files)
- **File mapping**: One pytest file per source module (`test_pass1.py` ↔ `nsm/_pass1.py`, `test_mcp_server.py` ↔ `tools/mcp_server.py`). One fixture directory per validator property, mapped to BR IDs via `business_rule: [...]` in `expected.yaml`.
- **Naming convention**: Fixtures `test.<kebab-property>` (goldens `test.golden-<universe>`); pytest `test_<module>.py` with `def test_<behaviour>()`; bug-hunt repros `test_bughunt_repro_<date>.py`.

### Test Grouping
- **Within-file structure**: Flat module-level functions under comment banners; only 5 files use `class Test*`.
- **Describe/context nesting**: One level at most.
- **Setup sharing**: Local helper builders (`_make_node`, `_graph`) that build real `NodeFile`/`UniverseGraph` objects; `conftest.py` only adds the repo root to `sys.path` and registers the `scene` marker. `tmp_path` and `parametrize` are common.

### Test Framework & Style
- **Framework**: pytest ≥ 8, plus the custom fixture runner in `nsm/validate.py --test` (exact structural compare against `expected.yaml`).
- **Assertion style**: Plain `assert`.
- **Mocking approach**: Minimal — `monkeypatch` for env/paths/root config; `subprocess` to run real CLIs and hooks end to end. Real objects and real universes are preferred over stand-ins.
- **Continuity marker**: `@pytest.mark.scene("scene.x", asserts=["scene.x/o4"], ...)` maps a test to self-model outcome IDs.

### Test Scope Preferences
- **Emphasis**: Behavioural regression per BR rule; contract and drift tests (`test_gate_drift`, `test_enum_registry_drift`, `test_authoring_guide`, `test_fixture_contract`, `test_workflows`, `test_packaging`, `test_plugin_build`); golden end-to-end runs over live universes.
- **Typical test-to-source ratio**: ~1:1 files (49 pytest files vs ~46 source modules), plus 133 fixtures over 31 engine modules.
- **What is NOT typically tested**: `tools/_slices.py`, `scripts/*.py`, HTML visualizer output; `nsm/_pass3_node_state.py` only via fixtures. No type or lint checks.

## Test Execution Strategy

The single home for how this project's tests run — the commands, the strategy, and the
environment they need. `/sparkle:build` Step 7 reads this section before falling back to
discovering commands from `package.json` / `pyproject.toml`, so a command recorded here is
the one that runs.

### Test Commands

#### Install (what a fresh checkout needs before any test runs)
```bash
pip install -r requirements-dev.lock
```

#### Unit Tests
```bash
# Run all pytest tests
python -m pytest tests/ -q

# Run tests for a specific module
python -m pytest tests/test_pass3_graph.py -q

# Bug-hunt repro tests (gated off by default)
STORYCOMPLETE_BUGHUNT=1 python -m pytest tests/test_bughunt_repro.py -v
```

#### Integration Tests
```bash
# Validator fixture regression corpus
python nsm/validate.py --test

# Validate all live universes / the self-model
python nsm/validate.py
python nsm/validate.py --universe story-complete
```

#### Full Suite (run once at each phase boundary)
```bash
python -m pytest tests/ -q && python nsm/validate.py --test
```

### Test Running Strategy
- [x] Always run from project root
- [x] Can run per-component safely
- [ ] Integration tests require special environment setup
- [x] Some tests should be skipped in CI (bug-hunt repros, gated by `STORYCOMPLETE_BUGHUNT=1`, fail by design until their bug is fixed)

### Test Discovery
- [x] Tests are automatically discovered
- [x] Tests must match specific patterns: pytest `tests/test_*.py`; fixtures `nsm/test/test.*/` (the count must equal `fixture_count` in `nsm/test/CORPUS.yaml` — adding a fixture means bumping it in the same PR, BR-G19)

### Test Isolation
- [x] Tests can run in parallel
- [ ] Tests must run sequentially
- [ ] Some tests have dependencies

### Environment Variables for Testing
```bash
STORYCOMPLETE_BUGHUNT=1   # Enable gated bug-hunt repro tests
```

### Mutation Testing

A sweep breaks the code on purpose and counts how many breaks the tests catch. It is an
occasional check on a suspect module, not a gate: `/sparkle:build` already mutation-tests each
phase's own diff without any of this. Record the setup here once a sweep has run;
`/sparkle:doctor` (C16) reports what it finds.

- **Tool**: [e.g., mutmut]
- **Config path**: [e.g., pyproject.toml [tool.mutmut]]
- **Baseline set**: not yet

```bash
# Run a sweep over one module
[Your command, e.g., mutmut run]
```

## Known Failures

Tests that already fail on the target branch, so a failing run is not read as news. Leave the
table empty when there are none. `/sparkle:ignite` offers to add a row when a test fails on the
target branch too; the build verifier reads this section and reports a listed failure as
`known`, not new. A test not listed here that fails is still a failure. When a listed test
passes again, the verifier says so: delete its row.

| Test id | What fails | Since / branch | Why it is known |
|---------|-----------|----------------|-----------------|
| `tests/test_mcp_server.py::test_get_schema_refuses_a_traversal_out_of_nsm` | `os.path.relpath` raises `ValueError: path is on mount 'C:', start on mount 'D:'` before the assertion runs | main @ 2929b7b (2026-11-11) | Windows-only: the test builds a relative path from `nsm/` to pytest's `tmp_path`, which fails when the repo and the temp folder are on different drives. Passes on Linux CI. A test bug, not a product bug. |

---

## Notes

- Keep this file updated during the BUILD phase when conventions change
- Keep Guiding Principles current — add new principles when foundational patterns emerge
- When a new pattern appears to contradict an existing Guiding Principle, flag this explicitly
- Everything about tests belongs here — how they are written and how they are run are the
  same subject; splitting them across files is what this structure replaced
- Any change to `universes/three-pigs/` must be checked against `test.golden-three-pigs` explicitly
