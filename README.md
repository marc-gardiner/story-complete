# Story Complete

A specification system where the graph emerges from the narrative. If you can't tell a coherent story about how your product works, the spec has a gap.

## Get started

```bash
python nsm/validate.py --universe career-compass   # validate a single universe
python nsm/validate.py                             # validate all universes
python nsm/validate.py --test                      # run the regression suite
```

## Documentation

- [SETUP](docs/SETUP.md) — installation and environment setup
- [AUTHORING](docs/AUTHORING.md) — templates and session tasks for authoring nodes
- [ROADMAP](docs/ROADMAP.md) — active phase and open work
- [PRINCIPLES](docs/PRINCIPLES.md) — closed design decisions and governance rules
- [VISION](docs/VISION.md) — long-term strategy and Phases 4–6

## Universes

| Universe | Genre | Role |
|---|---|---|
| `story-complete` | product-spec | Golden reference — Story Complete modelled with itself |
| `career-compass` | product-spec | Primary product-spec example universe |
| `three-pigs` | episodic-comedy | Golden fixture for the regression test corpus |
| `curse-of-strahd` | game-campaign | Large-scale arc coherence and scoped overlay |
| `plausible` | product-spec | Minimal viable product-spec (OSS brief) |
| `curriculum-unit` | serialized-drama | Prerequisite chains and serialized character development |
| `requirements-conflict` | contract | `contradicts`-as-warning for conflicting requirements |
| `issue-triage` | maintenance-service | `branching_outcomes_required` for diagnostic workflows |
