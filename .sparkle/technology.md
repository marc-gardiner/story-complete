# Technology

This file documents the technology stack, infrastructure, external services, and the commands that build and check this project. It serves as a reference for understanding technical decisions and helps maintain consistency across development phases.

> Test commands do **not** live here — their single home is `.sparkle/standards.md` § Test
> Execution Strategy, alongside how tests are written (see `context/sparkle-manifest.md`). The
> one exception is § Coverage below, which runs only when the `diff-coverage` dimension is on.
> Component paths and languages live in `.sparkle/architecture.md` § Component Structure.

## Technology Stack

### Runtime Environment
- Python: `>=3.11` (`pyproject.toml` `requires-python`) — the floor is real: `tomllib` reads `pyproject.toml` (`nsm/_version.py`) and `.story-complete.toml`
- CI and the composite Action run Python 3.11; the lock files were compiled on 3.12
- No container platform: no Dockerfile, docker-compose or Kubernetes (a stray `.dockerignore` exists)

### Languages & Frameworks
- Python 3.11+ — the whole engine (`nsm/`, `tools/`, `scripts/`)
- Bash — spec-repo pre-commit hook (`templates/spec-repo/pre-commit`) and CI steps
- Markdown + JSON front-matter — universe nodes (`universes/**`)
- YAML — schema and gate files (`nsm/meta.*.yaml`; `meta.schema.yaml` is `version: "1.21"`)
- HTML — visualizer templates (`tools/visualize_template.html`, `tools/visualize_radial_template.html`)
- CLI framework: stdlib `argparse`
- MCP: `mcp` (FastMCP), stdio transport only (`tools/mcp_server.py`)
- No web or API framework

### Dependencies
- Base: `pyyaml>=6.0` (locked 6.0.3) — the only base dependency; Passes 1–3 are stdlib + PyYAML by design
- Optional extra `[mcp]`: `mcp>=1.0` (locked 1.30.0), which pulls pydantic, httpx, starlette, uvicorn, jsonschema, anyio
- Dev (`requirements-dev.txt`): `-r requirements.txt`, `pip-audit>=2.7`, `pytest>=8.0`
- No Anthropic SDK: reasoning modules are registry entries in `nsm/meta.reasoning-modules.yaml`; no code calls a model

### Data Layer
- No database. Data is plain files in git: markdown nodes under `universes/<name>/{characters,locations,objects,scenes,stories,rules,conditions,arcs,eval_results}/`, YAML meta files in `nsm/`, derived JSON in `data/`
- A consuming repo may declare its universe root in `.story-complete.toml` (`universes_root`, BR-G12); this repo uses the default `universes/`

### API & Communication
- MCP over stdio — 6 tools (`list_universes`, `validate_universe`, `serialize_universe`, `export_context`, `rename_node`, `get_schema`); any `MCP_TRANSPORT` other than `stdio` exits 2
- Console scripts (`[project.scripts]`): `nsm-validate` (`nsm._cli:main`), `nsm-context` (`tools.nsm_context:main`), `nsm-serialize` (`tools.serialize:main`), `nsm-ratify` (`nsm._ratify:main`), `nsm-rename` (`nsm._rename:main`), `nsm-mcp` (`tools.mcp_server:main`, needs `[mcp]`)

### Infrastructure & Deployment
- Packaging: setuptools `>=68`, package `story-complete` 0.5.0, packages `nsm` + `tools`, package data `nsm/*.yaml`, `nsm/test/**/*`, `tools/*.html`
- Lock files: pip-tools — `requirements.txt` → `requirements.lock`, `requirements-dev.txt` → `requirements-dev.lock`
- CI `.github/workflows/validate.yml` (push to main, PRs):
  - job `validate`: install `requirements-dev.lock` → `pip-audit -r requirements.lock` → `python tools/nsm_context.py guide --check` → `python -m pytest tests/ -q` → `python nsm/validate.py --test` → `python nsm/validate.py --format json` → packaging smoke test in a clean venv → upload `validation-report`
  - job `plugin`: `python tools/build_plugin.py --check` → `claude plugin validate plugin`
- Release `.github/workflows/release.yml` (on `v*` tag or dispatch): tag must equal the pyproject version → pytest + `--test` → `python -m build --wheel` → `gh release create/upload` (no `--clobber`)
- `action.yml` — composite Action "Story Complete — Validate Universe": downloads the pinned release wheel with a PAT, installs it, runs `nsm-validate`; inputs reach bash only through `env:` (BUG-D14)

### Development Tools
- No linter, formatter or type checker configured (no ruff, black, mypy, flake8, pre-commit config, `[tool.*]` sections)
- Supply-chain audit: `pip-audit -r requirements.lock`
- Drift checks: `python tools/nsm_context.py guide --check` (BR-G10), `python tools/build_plugin.py --check` (BR-G18)
- Claude Code hooks (`.claude/settings.json`): PreToolUse `.claude/hooks/protect_files.py`; PostToolUse `.claude/hooks/validate_node.py`

### External Services
- GitHub Releases: engine wheel distribution; the engine repo is private, so consumers need a PAT
- Environment variables read: `CLAUDE_PROJECT_DIR` (hooks), `MCP_TRANSPORT` (must be unset or `stdio`), `STORYCOMPLETE_BUGHUNT=1` (enables gated bug-hunt repro tests)

## Development Commands

`/sparkle:build` Step 7 reads this section before falling back to discovering commands from
`package.json` / `pyproject.toml` / `Makefile`, so a command recorded here is the one that runs.
Leave a subsection at its placeholder and discovery owns the question.

### Linting
```bash
# Auto-fix linting issues
# (no auto-fixer configured)

# Check linting — supply-chain audit and the two drift checks CI runs
pip-audit -r requirements.lock
python tools/nsm_context.py guide --check
python tools/build_plugin.py --check
```

### Type Checking (if applicable)
```bash
# Not configured — no type checker in this project
```

### Building
```bash
# Build the wheel (what release.yml runs; needs the `build` package)
python -m build --wheel

# Regenerate derived artefacts
python tools/nsm_context.py guide          # docs/AUTHORING-GUIDE.generated.md
python tools/build_plugin.py               # plugin/ from its sources
```

### Latency
Read only when `.sparkle/quality.md` turns `latency` on (enforce or advise). `/sparkle:build`
Step 7 runs this one command, with a 300-second timeout, on a phase that touches an API, and
scores what it prints by Apdex (`scripts/latency-apdex.sh`; the target `T` is latency's
`standard:` in `quality.md`, e.g. `"Apdex T=300ms"`). The command starts the service, sends
its requests, stops the service, and prints one response time in milliseconds per line on
stdout; anything else goes to stderr. A line that is not a number, no lines, a non-zero exit or
the timeout is `not covered`, never a pass.
```bash
# One command; prints one response time in ms per line
[Your command, e.g., ./scripts/latency-sample.sh]
```

### Evals
Read only when `.sparkle/quality.md` turns `output-accuracy-evals` or `grounding` on (enforce or
advise). `/sparkle:build` Step 7 runs this one command, from the repo root with stdin closed and a
600-second timeout, on a phase that touches an LLM (`scripts/eval-run.sh`). It runs the project's
own eval suite, with any framework, against the model it chooses, so it needs the API key where
Step 7 and CI run. It prints one line per case on stdout, anything else on stderr:
`pass <case-id> [<tag>...]` or `fail <case-id> [<tag>...]`, with optional `<key>=<value>` fields
(`tokens=<n>`, a whole number, is the one Sparkle reads, for later). Tag a case `grounding` to
count it for `grounding` too (OWASP AI Testing Guide v1 AITG-APP-11: a question about something
the sources do not hold passes only on "not in the sources"). A line in another shape, a case id
twice, no lines, the timeout, or a non-zero exit with no lines is `not covered`, never a pass.
```bash
# One command; prints one pass|fail <case-id> [<tag>...] line per case
[Your command, e.g., python -m evals --sparkle-lines]
```

### Coverage
Read only when `.sparkle/quality.md` turns `diff-coverage` on (enforce or advise). `/sparkle:build`
Step 7 then runs this in place of the test command, so it must run the whole suite. It writes
an LCOV tracefile or a Cobertura XML report to the `Report:` path (from the repo root), which
`scripts/diff-coverage.sh` reads for the share of this phase's changed lines a test ran. A
failed run, or no report, is `not covered`, never a pass. Left at the placeholder, Step 7 runs
the plain test command and the reading is `not covered`.
```bash
# Run the whole suite with coverage, writing an LCOV or Cobertura XML report
[Your command, e.g., pytest --cov --cov-report=xml:coverage.xml, npx jest --coverage --coverageReporters=lcov]
```
Report: `[path, e.g., coverage.xml, coverage/lcov.info]`

### Running
`/sparkle:verify` reads this section to run the project the way a user would, when there is
no browser journey to walk. Record the command a user types, or the request they send, and
anything that must be running first. Leave it at the placeholder and verify looks for a
command in `package.json`, `pyproject.toml`, a `Makefile` or the main file, and says what it
found before it runs it.
```bash
# How a user starts or calls this project
python nsm/validate.py --universe three-pigs        # repo mode
nsm-validate --universe three-pigs                  # installed console script
nsm-context export --universe three-pigs            # AI context export
python tools/serialize.py --universe three-pigs     # serialized JSON

# MCP server (stdio; needs the [mcp] extra)
nsm-mcp
```

<!-- AUTO-MANAGED: c4-references-start -->
## C4 References

<!--
  This section is auto-managed by /sparkle:c4. Run /sparkle:c4 to refresh.
  Do not hand-edit between the AUTO-MANAGED markers — edits are overwritten.
-->

For runtime architecture, deployment topology, and tech-stack mapping per container, see:

- **Container index** (one-line-per-container): [.sparkle/c4/c4-container.md](./c4/c4-container.md)
- **System-wide container diagram + cross-container matrix**: [.sparkle/c4/c4-container-relationships.md](./c4/c4-container-relationships.md)
- **Per-container detail docs** (always-on, one per container): [.sparkle/c4/containers/](./c4/containers/)
- **API specifications referenced from**: container detail docs (do not duplicate schemas inline; see canonical schema paths)

This file (`technology.md`) remains the canonical source for:

- Development Commands (lint, type-check, build)
- Tech versions (runtimes, frameworks, libraries)
- External services and API/communication details

Component Structure (file paths, languages) lives in `architecture.md`; test
commands and test directories live in `standards.md`.

The Container-level C4 doc summarizes deployment topology and references this file for tech versions — it does not duplicate them.

**Last refreshed**: 2026-11-11T13:56:22Z
**Plugin version**: 20.0.1

<!-- AUTO-MANAGED: c4-references-end -->

## Recent Technology Changes

### 2026-07-22 - Hosted tier removed
- **What Changed**: Supabase API-key middleware and the hosted MCP transport were removed; the MCP server is stdio only
- **Reason**: Phase 4 (hosted SaaS) shelved
- **Impact**: No network surface, no auth, no data store
- **Migration Notes**: MCP dependencies are an optional extra (`story-complete[mcp]`)

---

## Notes

- Keep this file updated during the BUILD phase when new technologies are introduced
- Document the "why" behind technology choices, not just the "what"
- Include version numbers and configuration locations for maintainability
- Update Development Commands when build, lint, or type-check commands change
