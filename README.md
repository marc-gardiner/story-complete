# Story Complete

A specification system where the graph emerges from the narrative. If you can't tell a coherent story about how your product works, the spec has a gap.

Story Complete treats the specification as an engineering artifact. Characters, locations, objects, scenes, stories, and rules are first-class nodes in a markdown file graph. The graph is not imposed by a schema — it emerges from the narrative connections declared in each file. The validator runs deterministic integrity checks across that graph: schema conformance (Pass 1), reference resolution (Pass 2), semantic graph rules (Pass 3), and universe-level fixture assertions (Pass 3L2). Scenes are the fixtures. No separate test files.

## Prerequisites

Python 3.9+ and PyYAML:

```bash
pip install pyyaml
```

## Validator

```bash
python nsm/validate.py --universe career-compass     # validate a single universe
python nsm/validate.py                               # validate all universes
python nsm/validate.py --test                        # run the regression suite
python nsm/validate.py --universe career-compass --format json   # machine-readable output
python nsm/validate.py --universe career-compass --as-of milestone-2   # validate at a milestone boundary
python nsm/validate.py --path .untracked/my-universe # validate a universe outside universes/
```

Passes 1–3L2 are fully deterministic. A blocking failure exits non-zero. `--format json` produces structured output for downstream tooling (consumed by `tools/serialize.py`).

## Schema

Node schemas and meta-files live in `nsm/`. Always read `nsm/meta.schema.yaml` and `nsm/meta.connection-types.yaml` before authoring a node — never infer a schema from an example file.

## Documentation

- [SETUP](docs/SETUP.md) — installation and environment setup
- [AUTHORING](docs/AUTHORING.md) — templates and session tasks for authoring nodes
- [CONTRIBUTING](docs/CONTRIBUTING.md) — maintenance triggers and schema version change checklist
- [ROADMAP](docs/ROADMAP.md) — active phase and open work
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
