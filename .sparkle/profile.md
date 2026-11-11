# Project profile

<!-- sparkle:profile 1 · format: templates/profile-template.md · checked by scripts/profile-check.sh -->

## Purpose
> Derived from README.md, docs/PRINCIPLES.md, CLAUDE.md — re-run /sparkle:ignite to refresh; edit the source, not this.
- Story Complete is a system ontology tool for product teams. (Story Complete)
- You build a formal, validated graph of how the product works: characters, scenes, locations, objects, stories and rules, connected by typed directed edges. (Story Complete)
- The graph makes the product's structure machine-readable, integrity-checkable and AI-consumable. (Story Complete)
- If you can't tell a coherent story about how your product works, the spec has a gap. (Story Complete)
- The graph is not imposed by a schema. It emerges from the narrative connections declared in each file. (Story Complete)
- It is also described as a collaborative narrative product modeller. (What We Are Building)
- What no existing tool does is validate the relationships between artifacts rather than one artifact at a time. (What We Are Building)
- Specifications are markdown files organised as narrative nodes: characters, locations, objects, scenes, stories, arcs and rules. (What This Project Is)
- Each scene is a state transition. `preconditions` are the guard conditions and `world_change` is the transition output. (What This Project Is)
- Teams design products as a graph of stories, using an LLM-powered authoring assistant and a multi-pass validation pipeline. (What We Are Building)
- Out of scope: managing implementation, replacing design tools, managing code, and replacing World Anvil. (What Is Deliberately Out of Scope)
- Story Complete is the design layer. Jira is the execution layer. (Foundational Decisions > 1)
- The self-model universe is the product spec'd with itself and must stay current with every shipped capability. (Universes)

## Personas
> Derived from docs/VISION.md, docs/DEVELOPER-EXPERIENCE.md — re-run /sparkle:ignite to refresh; edit the source, not this.
- The buyer is a VP Engineering or Head of Product at a Series B to pre-IPO SaaS company, with an engineering org of 50-200 people. (The Buyer)
- The buyer's PMs write stories in Jira and nobody validates the model underneath them. (The Buyer)
- The buyer can report velocity, coverage, incidents and cycle time, but cannot report whether the product makes sense as a system. (The Buyer)
- Audience 1, Developers: the CLI plus reference universes. These are technical early adopters. (Go-to-Market: Audience and Channels)
- Audience 2, Knowledge Workers: the Obsidian plugin. It aims at PMs, product designers and knowledge workers. (Go-to-Market: Audience and Channels)
- Audience 3, Product Leaders: web CMS and marketing, with Team-tier collaboration. (Go-to-Market: Audience and Channels)
- Narrative Driven Development (NDD) practitioners are the warmest possible audience. (Competitive Landscape and Timing)
- The "Spec Author" writes nodes in Markdown in Claude Code, Cursor or VS Code. (Developer Experience - The Authoring Loop)
- The "AI Agent" (Claude, Cursor or GitHub Action) generates implementation artifacts from the spec. (Developer Experience - The Authoring Loop)

## Principles
> Derived from docs/PRINCIPLES.md, CLAUDE.md — re-run /sparkle:ignite to refresh; edit the source, not this.
- These are the closed, foundational decisions. They are not revisited without a documented reason. (Story Complete - Principles)
- The spec is the test and there is no second document. The scene is the fixture. (Human Experience Principles > 1)
- Human gates exist only for genuine design decisions. A gate resolvable by reading artefacts is a validation pass. (Human Experience Principles > 2)
- The file is the context and there is no handoff document. `decision_log` captures reasoning in the file. (Human Experience Principles > 3)
- The primary risk is building the wrong thing faster. (Human Experience Principles > 4)
- The harness answers "does the product make sense?", which tests do not. (Human Experience Principles > 5)
- The file is the unit of storage. Markdown is portable. When the index and the files diverge, files win. (Foundational Decisions > 2)
- The format is JSON front matter plus a markdown body, with `{{variable.path}}` interpolation. (Foundational Decisions > 3)
- Validation is multi-pass with a strict determinism boundary. (Foundational Decisions > 4)
- Persuasion becomes enforcement. The typed graph is the authority and the model cannot violate it without being caught. (The Enforcement Principle)
- Rule 1: never add a Claude API call outside a registered reasoning module. (Non-Negotiable Rules > 1)
- Rule 3: rules govern objects, not the reverse. Rule 4: contradictions must be resolved before merge. (Non-Negotiable Rules)
- Rule 5: meta files are the source of truth for schemas. Rule 6: world changes must be satisfiable. (Non-Negotiable Rules)
- Rule 7: graph flatness over permutative branching. (Non-Negotiable Rules > 7)
- Documentation drives schema. Schema drives validator. Validator drives reference universes. (Development Workflow)

## Architecture
> Derived from docs/ARCHITECTURE.md, CLAUDE.md — re-run /sparkle:ignite to refresh; edit the source, not this.
- Layers: Universe (markdown nodes, source of truth), Schema (`nsm/meta.*.yaml`), Validate (`nsm/validate.py` + `nsm/_*.py`). (Layers)
- Further layers: Serialize (`tools/serialize.py`), Context export (`tools/nsm_context.py`), MCP Server (`tools/mcp_server.py`, stdio). (Layers)
- Further layers: Radial visualizer, Mermaid graph, and Continuity, which validates implementation artifacts against the spec (marked planned). (Layers)
- Flow: validated Universe feeds Serialize and Context export. universe.json feeds the AI Harness and the Continuity arms. (System Diagram)
- The Continuity arms are Test, Architecture and Experience. They write `eval_result` nodes back into the universe. (System Diagram)
- Everything inside Platform Core is deterministic: no LLM calls, no network, no randomness. (Determinism boundary)
- The only LLM-touching path is Pass 4 reasoning modules, registered in `nsm/meta.reasoning-modules.yaml`. (Determinism boundary)
- Continuity Layer 4 uses a delegation prompt pattern: the calling agent runs the prompt locally and the server never consumes tokens. (Determinism boundary)
- Continuity runs five layers, 0 Extraction to 4 Semantic adequacy. Layers 0-3 are deterministic and block. Layer 4 is a delegated LLM and only warns. (The continuity layer taxonomy)
- An LLM judgment never gates a merge. (The continuity layer taxonomy)
- Staleness is a conformance state: a stale `eval_result` hash means conformance unknown, not passing. (The continuity layer taxonomy)
- Self-model loop: `universes/story-complete/` specifies Story Complete, and Continuity runs against it. (Continuity and the self-model)
- Passes: 1 schema conformance, 2 reference resolution, 3 semantic graph, 4 universe fixture assertions. Pass 3 is skipped for stubs and when Pass 2 fails. (NSM Validator)
- Directory layout: `docs/`, `tools/`, `templates/`, `action.yml`, `nsm/` (meta files plus test), and `universes/`. The folder structure is the ontology. (What This Project Is)
- Connections are typed claims, enforced by the integrity checker. (Connection Semantics)

## Layout
| Path | Role | New files | Tests |
|---|---|---|---|
| nsm/ | Validator engine (passes 1-4, `validate.py`, `_*.py`) plus the `meta.*.yaml` schema files. By count the directory is mostly fixtures, see nsm/test/. | py (engine); yaml (meta.*) | tests/ |
| nsm/test/ | Regression fixtures: 133 `test.<name>/` dirs, each with node .md files and `expected.yaml`. Plus CORPUS.yaml and baseline.py. | md | Run by `python nsm/validate.py --test`. Fixture contract is checked by tests/test_fixture_contract.py. |
| tools/ | Tooling: serialize, nsm_context, mcp_server, visualize, continuity_*, eval_writer, build_plugin. Legacy exception: two .html templates. | py | tests/, `test_<module>.py` |
| tests/ | pytest unit suite, 51 test files plus golden/continuity-plan-plausible.json | py | This is the test dir. |
| scripts/ | One-off audit and derive scripts | py | none found |
| universes/ | 8 spec universes (nodes are markdown with a JSON header) | md | Validated by `nsm/validate.py` and golden fixtures in nsm/test/ |
| plugin/ | Built Claude plugin, generated from sources | json / md | tests/test_plugin_build.py, plus CI `build_plugin.py --check` and `claude plugin validate plugin` |
| templates/ | Spec-repo templates (CLAUDE.md, hooks, CI) | md | tests/test_workflows.py, tests/test_pre_commit_hook.py |
| .claude/ | Hooks (protect_files.py, validate_node.py) and a command | py | tests/test_protect_files.py |
| data/ | JSON data files | json | none found |

Type-checking in CI: no. There is no mypy or pyright.

## Testing
- Framework: pytest>=8.0 with plain `assert`. The fixture style is `tmp_path`, with helpers such as `_write_node` and `_universe`. A custom `scene(...)` marker is registered in tests/conftest.py.
- File naming: `tests/test_<module>.py`. Bug-hunt repros are `test_bughunt_repro_YYYY_MM_DD.py` (date suffix optional), gated off by default by the `bughunt` decorator in tests/bughunt_gate.py, which needs `STORYCOMPLETE_BUGHUNT=1`.
- Grouping: one file per module or pass (test_pass1 through test_pass4, test_pass3_*). Dated bug-hunt files hold the repros.
- Shared setup: tests/conftest.py only puts the repo root on sys.path and registers the marker. Helpers are per file. tests/golden/ holds a golden JSON.
- Scope: unit tests, drift checks (authoring guide, BR-ID uniqueness, gate specs, enum registry, plugin build) and packaging tests. A second layer is the 133 deterministic regression fixtures run by `python nsm/validate.py --test`. Four of them are golden fixtures over whole universes.
- E2E framework: none. The CI "Packaging smoke test" installs a wheel into a clean venv and runs the console scripts.
- Deliberately not tested: Pass 4 LLM reasoning checks are on-demand only and are "not covered by this corpus" (nsm/test/README.md). tests/test_mcp_server.py is the only MCP test file.
- Mutation config: none found.

## Stack
- Language: Python >=3.11 (pyproject requires-python; CI uses 3.11)
- Framework: none for the engine (stdlib plus PyYAML>=6.0); `mcp>=1.0` (FastMCP) for the optional MCP server; pytest>=8.0 for tests
- Database or storage: none. Markdown and YAML files on disk are the store.
- Build tool: setuptools>=68 (setuptools.build_meta), `python -m build --wheel`
- Infrastructure tool: GitHub Actions (validate.yml, release.yml, composite action.yml). `.dockerignore` exists but there is no Dockerfile.

## External systems
- GitHub Releases and the gh CLI: release.yml publishes the wheel. action.yml downloads the pinned engine wheel from the marc-gardiner/story-complete releases using a token.
- GitHub Actions artifact store: validate.yml uploads validation-report.json via upload-artifact.
- PyPI via pip and pip-audit (the vulnerability audit of requirements.lock): validate.yml.
- npm registry and the Claude Code CLI (`npm install -g @anthropic-ai/claude-code`, then `claude plugin validate plugin`): validate.yml.
- MCP client (stdio): tools/mcp_server.py serves tools over stdio only. plugin/.mcp.json runs `nsm-mcp`.

## Commands
### Install
```bash
pip install -r requirements-dev.txt
```
### Test
```bash
python -m pytest <files>
```
One test: `python -m pytest tests/<file>.py::<test_name> -q`
### Full Suite
```bash
python -m pytest tests/ -q
python nsm/validate.py --test
python nsm/validate.py
python tools/nsm_context.py guide --check
python tools/build_plugin.py --check
```
### Build
```bash
python -m build --wheel
```
### Lint
None: no linter is configured. pyproject.toml has no ruff, flake8 or pylint section, there is no ruff, flake8, pylintrc or pre-commit-config file, and validate.yml has no lint step.
### Type Check
None: no type checker is configured. pyproject.toml has no mypy or pyright section, there is no mypy.ini, and neither validate.yml nor release.yml runs one.
### Coverage
None: no coverage tool is configured. pyproject.toml, requirements-dev.txt, the two workflows and tests/conftest.py contain no pytest-cov or coverage settings.
### Evals
None: no eval command is declared. tools/eval_writer.py only writes eval_result nodes from a Continuity report; nothing in pyproject.toml or the workflows runs evals.
### Latency
None: no latency or benchmark command in pyproject.toml, the workflows or the tools.
### Run
```bash
python nsm/validate.py --universe <name>
python tools/serialize.py --universe <name>
python tools/nsm_context.py export --universe <name>
python tools/visualize.py <universe>.json --output out.html
nsm-mcp
```

## Known Failures
| Test | What fails | Since | Why known |
|---|---|---|---|
| tests/test_mcp_server.py::test_get_schema_refuses_a_traversal_out_of_nsm | `os.path.relpath` raises `ValueError: path is on mount 'C:', start on mount 'D:'` when the pytest temp dir and the repo sit on different Windows drives | origin/main at 2929b7b (test last changed 2026-07-22) | Fails the same way on origin/main in a clean worktree; environment-specific (repo on D:, temp on C:), not a regression |

## Sources
| Question | State | Source | Checked |
|---|---|---|---|
| purpose | derived | README.md, docs/PRINCIPLES.md, CLAUDE.md | blob 94946e0fec2b, blob 483efd32a5b0, blob 20fb1ccb32e9 |
| personas | derived | docs/VISION.md, docs/DEVELOPER-EXPERIENCE.md | blob 8b6d3bed416c, blob 5faa673eea5f |
| principles | derived | docs/PRINCIPLES.md, CLAUDE.md | blob 483efd32a5b0, blob 20fb1ccb32e9 |
| architecture | derived | docs/ARCHITECTURE.md, CLAUDE.md | blob 80655be65571, blob 20fb1ccb32e9 |
| layout | value | git ls-files | 2026-11-11 |
| testing | value | tests/conftest.py, tests/bughunt_gate.py, nsm/test/README.md, nsm/test/CORPUS.yaml, .github/workflows/validate.yml, requirements-dev.txt | blob bfbdfc6885c1, blob fbd2378808c8, blob affbfa557927, blob 909c8415b16a, blob a7cedb40a4e6, blob 4273acdc8aa0 |
| stack | value | pyproject.toml, requirements.txt, requirements-dev.txt, .github/workflows/validate.yml, .github/workflows/release.yml, action.yml | blob 36e4e9d268ab, blob 9ae0ed6843bf, blob 4273acdc8aa0, blob a7cedb40a4e6, blob 7f821e2a7ad0, blob 4d49c882c52b |
| external-systems | value | .github/workflows/release.yml, .github/workflows/validate.yml, action.yml, plugin/.mcp.json, tools/mcp_server.py | blob 7f821e2a7ad0, blob a7cedb40a4e6, blob 4d49c882c52b, blob b72b3de49f7c, blob 01158092043c |
| commands | value | pyproject.toml, requirements-dev.txt, .github/workflows/validate.yml, .github/workflows/release.yml | blob 36e4e9d268ab, blob 4273acdc8aa0, blob a7cedb40a4e6, blob 7f821e2a7ad0 |
| known-failures | value | ran at ignite on origin/main | 2026-11-11 |
