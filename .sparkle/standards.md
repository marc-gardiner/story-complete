# Engineering Standards

This file documents how code is written and how tests are written and run in this project. It is the single home for guiding principles, code organization conventions, and everything about testing — agents validate their work against it.

## Guiding Principles

| Principle | Description |
|-----------|-------------|
| Enforcement over persuasion | The typed graph is the authority. When generated output overrides the spine, the deterministic validator catches it as a graph violation (`CLAUDE.md` § The Enforcement Principle). |
| Determinism boundary (Rule 1) | Claude API calls only inside reasoning modules registered in `nsm/meta.reasoning-modules.yaml`. Parser, integrity checker and coverage tools stay deterministic (`docs/decisions/0001-determinism-boundary.md`). |
| Scenes are the fixtures (Rule 2) | A scene's `## Setup` is the fixture, `## Expected Outcomes` the assertions, `## When It Goes Wrong` the adversarial set. No separate fixture files for scenes. |
| Rules govern objects (Rule 3) | Rule nodes point at objects via `applies_to`; objects never hold thresholds inline. |
| Contradictions block merge (Rule 4) | A `contradicts` edge blocks both nodes until the resolution is documented. |
| Meta files are the schema truth (Rule 5) | Read `nsm/meta.schema.yaml` and `nsm/meta.connection-types.yaml` before authoring a node; never infer a schema from an example. |
| Satisfiable world changes (Rule 6) | Every precondition must be produced by an upstream `world_change`. |
| Graph flatness (Rule 7) | Prefer `condition.` nodes over permutative branching. |
| Docs → schema → validator → universes | Validator capability changes go: `docs/BUSINESS-RULES.md` → self-model (`universes/story-complete/`) → `nsm/meta.*.yaml` → fixture in `nsm/test/` → `nsm/_pass*.py`. |
| Self-model currency | `universes/story-complete/` specs the product. Any shipped capability change updates it in the same PR. |
| Fixture before code | A regression fixture defines a check before the check exists; `nsm/test/CORPUS.yaml` pins the fixture count (BR-G19). |
| Protected files | `.claude/hooks/protect_files.py` (PreToolUse) blocks edits to `nsm/meta.*.yaml`, `docs/PRINCIPLES.md`, `docs/BUSINESS-RULES.md` and the hooks. Changing them needs the owner. |
| Root resolved, not assumed (BR-G12) | A missing universe root is exit 2, never a silent fallback (`nsm/_root.py`). |
| Local-first, minimal deps | Passes 1-3 need only stdlib + PyYAML; MCP is an optional extra. |
| No concrete tech in nodes | API, framework or database names appear only in `nsm/meta.reasoning-modules.yaml`. |
| Immutable eval_result nodes | A new run writes a new node; existing ones are never edited. |

Commit convention: `feat|fix|refactor|risk|test(<scope>): ...` with scopes such as character, scene, story, rule, validator, meta, fixture (`CLAUDE.md` § Git Commit Conventions).

## Code Organization Patterns

### Source Language & Default Extensions
- **Primary language**: Python 3.11+ — `.py`. Spec content is markdown nodes with a fenced JSON header; schemas and fixture expectations are `.yaml`.
- **Other languages permitted?**: No new non-Python source. `tools/*.html` are D3 templates only.
- **Type-checking enforced**: No. Code uses modern type hints but no mypy/pyright/ruff runs in CI.

### File Extension by Directory / Role

| Directory / Role | Extension | Notes |
|------------------|-----------|-------|
| `nsm/` (engine) | `.py` | Private modules are `_snake_case.py`, one per concern; SPDX header `LicenseRef-PolyForm-Internal-Use-1.0.0` |
| `nsm/meta.*.yaml` | `.yaml` | Protected; schema truth |
| `nsm/test/test.*/` | `.md` + `expected.yaml` | Fixture mini-universes |
| `tools/` | `.py` | Flat `snake_case.py` CLIs with `main()`; underscores, never hyphens |
| `tests/` | `.py` | `test_<module>.py` |
| `universes/<u>/<type>/` | `.md` | `{prefix}.{kebab-case}.md`, folder = node type |
| `scripts/` | `.py` | One-off audits |
| `docs/` | `.md` | |

### Module Structure
- **New tool shape**: a flat `tools/<name>.py` with an argparse `main()`; console scripts are hyphenated `nsm-*` in `pyproject.toml` `[project.scripts]`.
- **Pass 3 checks**: `_p3_check_<name>(nodes, ..., issues)` functions that append `Issue` objects; dispatched by `nsm/_pass3.py`.
- **Section dividers**: `# ─── Name ───`.

## Testing Patterns

### Test Organization
- **Test location**: two layers. `tests/` (pytest, ~51 files) and `nsm/test/test.*/` (133 data-driven regression fixtures run by `python nsm/validate.py --test`).
- **File mapping**: mostly one test file per source module (`tests/test_pass3_graph.py` ↔ `nsm/_pass3_graph.py`), plus cross-cutting drift and ratchet tests (`test_gate_drift`, `test_authoring_guide`, `test_workflows`, `test_packaging`, `test_plugin_build`).
- **Naming convention**: `tests/test_<module>.py`, `def test_<behaviour_sentence>()`.

### Test Grouping
- **Within-file structure**: flat module-level functions, grouped by comment banners (`# ── _p3_check_x ──`).
- **Nesting**: rare (a few `class Test*`).
- **Setup sharing**: file-local builder helpers (e.g. `_make_scene()`); `tests/conftest.py` only puts the repo root on `sys.path` and registers the `scene` marker.

### Test Framework & Style
- **Framework**: pytest
- **Assertion style**: plain `assert`, often with explanatory messages
- **Mocking approach**: minimal; prefer real `NodeFile` objects, `tmp_path` and real subprocesses. `monkeypatch` where needed; `pytest.importorskip("mcp")` for the optional extra.
- **Spec traceability**: `@pytest.mark.scene("scene.x", asserts=[...])` maps tests to self-model scenes.

### Test Scope Preferences
- **Emphasis**: unit and CLI-integration, plus data-driven fixtures
- **Typical test-to-source ratio**: ~1:1 files
- **What is NOT typically tested**: `nsm/_version.py`, `tools/_slices.py`, `scripts/*.py`; visualizers only lightly

## Test Execution Strategy

### Test Commands

#### Install (what a fresh checkout needs before any test runs)
```bash
pip install -r requirements-dev.lock
```

#### Unit Tests
```bash
# Run all unit tests
python -m pytest tests/ -q

# Run tests for a specific module
python -m pytest tests/test_<module>.py -q

# Run tests with coverage
[not configured — no coverage tool in requirements-dev]
```

#### Integration Tests
```bash
# NSM regression fixtures (data-driven)
python nsm/validate.py --test

# Validate one universe / all universes
python nsm/validate.py --universe <name>
python nsm/validate.py
```

#### Full Suite (run once at each phase boundary)
```bash
python -m pytest tests/ -q && python nsm/validate.py --test
```

Pre-PR drift checks, also run in CI (`.github/workflows/validate.yml`):
```bash
python tools/nsm_context.py guide --check    # BR-G10 authoring guide
python tools/build_plugin.py --check         # BR-G18 plugin
```

### Test Running Strategy
- [x] Always run from project root
- [x] Can run per-module safely
- [ ] Integration tests require special environment setup
- [x] Some tests are skipped by default: `tests/test_bughunt_repro*.py` run only with `STORYCOMPLETE_BUGHUNT=1` (repro tests for open bugs)

### Test Discovery
- [x] Tests are automatically discovered
- [x] Tests must match specific patterns: `tests/test_*.py`; fixtures `nsm/test/test.*/`

### Test Isolation
- [ ] Tests can run in parallel
- [x] Tests run sequentially (no xdist configured)
- [ ] Some tests have dependencies

### Environment Variables for Testing
```bash
STORYCOMPLETE_BUGHUNT=1   # enable gated bug-hunt repro tests
```

Known Windows-only failure (pre-existing, 2026-11-09): `tests/test_mcp_server.py::test_get_schema_refuses_a_traversal_out_of_nsm` fails when the repo and the temp dir are on different drives (`os.path.relpath` raises across mounts).

### Mutation Testing

- **Tool**: not yet
- **Config path**: none
- **Baseline set**: not yet

```bash
[not configured]
```

---

## Notes

- Keep this file updated during the BUILD phase when conventions change
- Keep Guiding Principles current — add new principles when foundational patterns emerge
- When a new pattern appears to contradict an existing Guiding Principle, flag this explicitly
- Everything about tests belongs here — how they are written and how they are run are the
  same subject; splitting them across files is what this structure replaced
