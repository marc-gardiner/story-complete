# Story Complete

Story Complete is a **system ontology tool** for product teams. Build a formal, validated graph of how your product works — characters, scenes, locations, objects, stories, and rules connected by typed directed edges. The graph makes your product's structure machine-readable, integrity-checkable, and AI-consumable. If you can't tell a coherent story about how your product works, the spec has a gap.

The graph is not imposed by a schema — it emerges from the narrative connections declared in each file. The validator runs deterministic integrity checks across that graph: schema conformance (Pass 1), reference resolution (Pass 2), semantic graph rules (Pass 3), and universe-level fixture assertions (Pass 4). Scenes are the fixtures. No separate test files.

## Quick Start

```bash
pip install pyyaml

# Validate a universe
python nsm/validate.py --universe career-compass

# Run the full regression suite
python nsm/validate.py --test

# Validate all universes
python nsm/validate.py
```

A blocking failure exits non-zero. WARNs surface as informational output and do not block. `--format json` produces structured output for downstream tooling.

## Prerequisites

Python 3.9+ and PyYAML. Install runtime dependencies:

```bash
pip install -r requirements.txt
```

Install dev dependencies (includes `pip-audit` and `pytest`):

```bash
pip install -r requirements-dev.txt
```

Run unit tests:

```bash
pytest tests/
```

## Serializer

Export a universe to JSON for AI consumption or downstream tooling:

```bash
python tools/serialize.py --universe career-compass
python tools/serialize.py --universe career-compass --slice gherkin   # QA-optimized
python tools/serialize.py --universe career-compass --slice stakeholder
python tools/serialize.py --list                                       # list all universes
```

## Schema

Node schemas and meta-files live in `nsm/`. Always read `nsm/meta.schema.yaml` and `nsm/meta.connection-types.yaml` before authoring a node — never infer a schema from an example file.

## Documentation

- [SETUP](docs/SETUP.md) — installation and environment setup
- [AUTHORING](docs/AUTHORING.md) — field reference, variable injection, and session task templates
- [CONTRIBUTING](docs/CONTRIBUTING.md) — maintenance triggers and schema version change checklist
- [ROADMAP](docs/ROADMAP.md) — active phase and open work
- [CHANGELOG](docs/CHANGELOG.md) — version history and completed work
- [PRINCIPLES](docs/PRINCIPLES.md) — closed design decisions and governance rules
- [VISION](docs/VISION.md) — long-term strategy and Phases 4–6

## Universes

| Universe | Genre | Role |
|---|---|---|
| `story-complete` | product-spec | Primary golden reference — the product spec'd with itself; must stay current with the tool |
| `career-compass` | product-spec | Full product-spec example universe |
| `three-pigs` | serialized-drama | Golden fixture for the regression test corpus |
| `curse-of-strahd` | game-campaign | Large-scale arc coherence and scoped overlay |
| `plausible` | product-spec | Minimal viable product-spec (OSS brief — Plausible Analytics) |
| `curriculum-unit` | serialized-drama | Prerequisite chains and serialized character development |
| `requirements-conflict` | contract | `contradicts`-as-warning for conflicting requirements |
| `issue-triage` | maintenance-service | `branching_outcomes_required` for diagnostic workflows |

One universe is validated but not present in this repo: `chronium` (product-spec, private) — lives in the separate Chronium product repo at `universe/chronium/` and is checked via `validate.py --path` / `visualize.py --path`, never copied here (see `docs/ROADMAP.md` § 4, Chronium).

---

## License

Dual-licensed. The **engine** (`nsm/*.py`, `tools/*.py`) is [PolyForm Internal Use 1.0.0](LICENSE): run it inside your organisation freely; you may not offer it to third parties. The **schema, templates, docs, and reference universes** are [Apache-2.0](LICENSE-APACHE).

Universes you author are yours — the engine validates your content, it does not acquire it.

Full boundary and reasoning: [docs/LICENSING.md](docs/LICENSING.md). Commercial licensing: marc.andrew.gardiner@gmail.com.
