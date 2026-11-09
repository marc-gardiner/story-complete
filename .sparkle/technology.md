# Technology

This file documents the technology stack, infrastructure, external services, and the commands that build and check this project. It serves as a reference for understanding technical decisions and helps maintain consistency across development phases.

> Test commands do **not** live here — their single home is `.sparkle/standards.md` § Test
> Execution Strategy, alongside how tests are written (see `context/sparkle-manifest.md`). The
> one exception is § Coverage below, which runs only when the `diff-coverage` dimension is on.
> Component paths and languages live in `.sparkle/architecture.md` § Component Structure.

## Technology Stack

### Runtime Environment
- Python: >=3.11 (`pyproject.toml`; `tomllib` needs 3.11). CI and release run 3.11; lockfiles were compiled with 3.12.

### Languages & Frameworks
- Python: 3.11+ - engine, tools, tests
- PyYAML >=6.0 (locked 6.0.3) - the only runtime dependency
- mcp >=1.0 (locked 1.30.0) - optional `[mcp]` extra, FastMCP server (`tools/mcp_server.py`)
- D3.js v7 (CDN) - visualizer HTML templates (`tools/visualize_template.html`)

### Data Layer
- No database. Universes are markdown files in git; engine rules are `nsm/meta.*.yaml`; `data/*.json` from `scripts/derive_path_affects.py`.
- Optional repo config: `.story-complete.toml` (`universes_root`).

### API & Communication
- MCP over stdio only (`tools/mcp_server.py`; `MCP_TRANSPORT` other than `stdio` exits 2). Tools: `list_universes`, `validate_universe`, `serialize_universe`, `export_context`, `rename_node`, `get_schema`.
- CLI: argparse, stdout; `--format json` for machine-readable output.

### Infrastructure & Deployment
- No Docker or Kubernetes.
- CI/CD: GitHub Actions — `.github/workflows/validate.yml` (pip-audit, guide check, pytest, fixtures, all-universe JSON report, packaging smoke test; plugin job runs `tools/build_plugin.py --check` and `claude plugin validate plugin`); `.github/workflows/release.yml` (tag → wheel → GitHub Release, no clobber).
- `action.yml`: composite merge-gate action for consumer spec repos.

### Development Tools
- Build: setuptools >=68; `python -m build --wheel`
- Lockfiles: pip-compile (`requirements.lock`, `requirements-dev.lock`)
- Supply chain: `pip-audit -r requirements.lock`
- Code Quality: no linter, formatter or type checker configured

### External Services
- GitHub (remote, Actions, Releases). Consumer repos need a PAT secret `STORY_COMPLETE_ENGINE_TOKEN` while the engine repo is private.
- PyPI (install only). Validation itself makes no network calls.

## Development Commands

### Linting
```bash
# Auto-fix linting issues
[not configured]

# Check linting
[not configured]
```

### Type Checking (if applicable)
```bash
[not configured]
```

### Building
```bash
# Build the wheel
python -m build --wheel

# Regenerate / check the generated plugin (BR-G18)
python tools/build_plugin.py
python tools/build_plugin.py --check

# Regenerate / check the authoring guide (BR-G10)
python tools/nsm_context.py guide --check
```

### Latency
```bash
[not applicable — no service]
```

### Evals
```bash
[not applicable — no code calls a model (Rule 1); reasoning modules in nsm/meta.reasoning-modules.yaml have no runner]
```

### Coverage
```bash
[not configured]
```
Report: `[none]`

### Running
```bash
# How a user calls this project
nsm-validate --universe story-complete
python nsm/validate.py --universe <name>
nsm-context export --universe <name>
```

<!-- AUTO-MANAGED: c4-references-start -->
## C4 References

<!--
  This section is auto-managed by /sparkle:c4. Run /sparkle:c4 to populate or refresh.
  Until /sparkle:c4 has been run for the first time, this section is a placeholder.
  Do not hand-edit between the AUTO-MANAGED markers — edits will be overwritten.
-->

C4 architecture documentation has not been generated for this project yet.

After `/sparkle:c4` runs, this section will contain pointers to the Container-level diagram and per-container detail docs (the C4 model places technology details at the Container level). This file (`technology.md`) will remain the canonical source for tech versions and build/lint commands; the C4 docs reference but do not duplicate them.

<!-- AUTO-MANAGED: c4-references-end -->

## Recent Technology Changes

### 2026-11-09 - Sparkle initialized
- **What Changed**: `.sparkle/` added; no technology change

---

## Notes

- Version mismatches spotted at ignite: `docs/SETUP.md` pipx example pins v0.2.0, `templates/spec-repo/pre-commit` v0.3.0, `action.yml` usage v0.5.0. `requirements.txt` lists `mcp` as a base dependency while `pyproject.toml` makes it an extra. README says Python 3.9+, `pyproject.toml` says 3.11+.
- Keep this file updated during the BUILD phase when new technologies are introduced
- Update Development Commands when build, lint, or type-check commands change
