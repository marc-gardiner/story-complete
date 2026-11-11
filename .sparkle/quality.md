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
    standard: "Apdex T=50ms"

  - id: privacy
    mode: off
```

## Notes

### latency
Passes 1-3 validation runs in under 50 ms, deterministic, no network (docs/DEVELOPER-EXPERIENCE.md > Determinism Boundary; docs/SALES-FUNNEL.md > Funnel Overview, "Pass 1-3 green in < 50 ms")
Stated in docs/DEVELOPER-EXPERIENCE.md, found by /sparkle:ignite on 2026-11-11.

Needs first, before it can be read: a Latency command in `.sparkle/profile.md` § Commands. Also not proposed yet: licence-compliance (needs an allow-list) and diff-coverage (needs a coverage command and its Report: path).

### privacy
Privacy and security: the MCP server does not listen on a network (stdio only), has no auth backend, stores no universe content remotely and consumes no server-side tokens (docs/MCP.md)
Stated in docs/MCP.md, found by /sparkle:ignite on 2026-11-11.
