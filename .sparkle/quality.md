# Quality

Which quality dimensions this project holds itself to, and against what standard. One entry per
dimension the project has a view on. The dimensions themselves (53 of them, what each asks, what
checks it, and its default) are Sparkle's registry, `context/quality-registry.yaml` in the
plugin; this file only records where the project differs from it.

**A dimension this file does not list keeps the registry's default.** With no entries, or no
file at all, a project gets what Sparkle's build already checks. Fourteen dimensions are
enforced: `functional-correctness`, `regression-safety`, `observability`, `code-security`,
`api-security` and `llm-security` (each only when the change has that surface),
`test-effectiveness`, `process-integrity`, and the standards agent's
`functional-completeness`, `resource-use`, `fault-tolerance`, `operability`, `structure-drift`
and `documentation-accuracy`. Three are advised (reported, never blocking):
`readability-complexity`, `code-smells` and `naming-glossary`. Every other dimension is `off`.

| Mode | What it means |
|---|---|
| `enforce` | Checked, and a failure blocks. Needs a dimension that has a checker |
| `advise` | Checked and reported. Never blocks |
| `off` | Not checked. Shown as not covered |
| `n/a — <reason>` | Does not apply to this project. The reason is required, and the reviewer sees it |

Each entry may also set `standard` (a named standard with its version pinned, or
`none — <reason>`), `threshold` (in the registry's unit, replacing its default) and `cadence`.
Check this file with `bash scripts/quality-topology-check.sh .sparkle/quality.md` (from the
plugin root); `/sparkle:ignite` runs it before it writes the file, and `/sparkle:doctor` reports it.

## Topology

```yaml
dimensions:
  - id: latency
    mode: off
```

## Notes

### latency
Pass 1-3 deterministic validation, "green in < 50 ms" (`docs/SALES-FUNNEL.md`). Prompt-cache and
latency notes in `nsm/meta.scalability-constraints.yaml` (`risk.solid-assessment-latency`).
Moved from the brownfield QUALITY block on 2026-11-09. Off: the project serves no HTTP API and
has no browser E2E, so nothing reads it.

### Left out at ignite (2026-11-09)
- `licence-compliance`: declined; it needs an allow-list of accepted SPDX ids.
- `diff-coverage`: no coverage command (no coverage tool in `requirements-dev.txt`).
- `output-accuracy-evals`, `grounding`: no eval command. The `llm` surface came from
  `tools/mcp_server.py` importing the MCP server SDK; no code calls a model (Rule 1).
