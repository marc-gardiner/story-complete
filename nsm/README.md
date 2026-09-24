# nsm/ — the engine

The validator (`validate.py` + `_pass*.py`), the canonicalization (`_canonical.py`),
the signer (`_ratify.py`), and the meta files the engine reads its rules from at
run time. The meta files ARE the engine — an install without them is not a working
validator. Decision rationale lives in [docs/decisions/](../docs/decisions/README.md).

## Meta-file index

| File | Owns | Read by | Drift guard |
|---|---|---|---|
| `meta.schema.yaml` | Node types, required/optional fields, enum_values, enum_enforcement, pass1_required, ratification semantics | Pass 1 (`_meta.py` loaders) | BR-G10 (generated guide), BR-G13 (enum mirrors), `tests/test_meta_loader.py` |
| `meta.connection-types.yaml` | Typed edge registry | Pass 1 connection-key check, Pass 2 | — |
| `meta.story-taxonomy.yaml` | story_type / scene_type registry, coverage rules | Pass 1 (via enum mirror), Pass 3 coverage | BR-G13 |
| `meta.invest-gate.yaml` | INVEST gate spec: rule ids + severities | `_pass3_invest.py` via `gate_severity` | BR-G11 (`tests/test_gate_drift.py`) |
| `meta.spidr-gate.yaml` | SPIDR gate spec: rule ids + severities | `_pass3_spidr.py` via `gate_severity` | BR-G11 |
| `meta.genre-profiles.yaml` | Genre profiles, check_override_keys | `validate.py` orchestration, `--genre-report` | override keys validated at load |
| `meta.domain-vocabulary.yaml` | Canonical term definitions (authoritative for prose) | BR-G13 mirror source for outcome_type | BR-G13 |
| `meta.emotion-vocabulary.yaml` | Emotional state vocabulary | `_pass3_node_state.py` (BR-I16) | — |
| `meta.instrumentation-registry.yaml` | Telemetry event registry | `_pass3_telemetry.py` (BR-T1…T4) | — |
| `meta.reasoning-modules.yaml` | Registered LLM modules (the determinism boundary's one door) | Pass 4 | ADR 0001 |
| `meta.variable-injection.yaml` | {{scope.field}} resolution rules | `_variables.py` (Pass 2) | — |
| `meta.scalability-constraints.yaml` | Known risks, experimental patterns | humans | — |

## Module map

| Module | Job |
|---|---|
| `validate.py` | Orchestrator: pass registry (`_PASSES`), fixture runner (`--test`), corpus pin |
| `_cli.py` | Argument parsing, output formatting, `main()` |
| `_node_io.py` | Node parser + NodeFile/Issue (BR-S18 lives here) |
| `_root.py` | Universe root resolution (BR-G12, ADR 0004) |
| `_meta.py` | Meta-file loaders and registries (BR-G16, BR-G11, BR-S17) |
| `_header.py` | Header field accessors, milestone filter |
| `_variables.py` | Variable-injection resolution (Pass 2) |
| `_pass1.py` | Pass 1 + `PASS1_CHECKS` registry |
| `_pass2.py` | Reference resolution |
| `_pass3.py` | Pass 3 orchestration + `PASS3_CHECKS` registry (checks live in `_pass3_*.py`) |
| `_pass4.py` | Universe fixture assertions |
| `_canonical.py` | The fingerprint: `content_hash` (BR-S19), `outcome_block_hash` (BR-CT6, ADR 0006) |
| `_ratify.py` | `nsm-ratify` — sign / unsign. Ratification is DISABLED (BR-S19, 2026-09-24): the block is written but Pass 1 does not verify it — switch is `_pass1.RATIFICATION_ENABLED` |
| `_node_write.py` | The one way the engine writes a fact into a node header |
| `_version.py` | Engine + schema version reporting |
| `check_rule_coverage.py` | BR catalogue ↔ fixture coverage check (runs after `--test`) |
| `test/` | Regression fixtures (see `test/README.md`); `CORPUS.yaml` schema pin; `baseline.py` refactor invariant |
