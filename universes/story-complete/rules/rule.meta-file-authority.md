```json
{
  "id": "rule.meta-file-authority",
  "type": "rule",
  "version": "1.0",
  "status": "active",
  "owned_by": "story-complete-team",
  "category": "reliability",
  "assertion": "The nsm/meta.*.yaml files are the source of truth for all schemas, taxonomies, check conditions, and vocabulary. No schema field, check condition, or vocabulary term may be inferred from example node files. Any change to a meta file must be reviewed against every downstream consumer: validator code, documentation, and reference universes.",
  "applies_to": ["object.nsm-validator"],
  "review_frequency": "on-architecture-change",
  "mitigation": "Protected file fence enforced by PreToolUse Claude Code hook. Any edit to a meta file requires explicit per-file approval from the project owner. Schema changes require a CONTRIBUTING.md checklist covering: validator code update, doc update, reference universe backfill, test fixture addition.",
  "tags": ["story-complete", "product-governance"]
}
```

# Rule: Meta-File Authority

## The World Physics

There are twelve authoritative source files in Story Complete. Everything else is downstream of them. The validator enforces them. The documentation explains them. The reference universes demonstrate them. When any of these three downstream layers drifts from the source files, the product contradicts itself.

**The full assertion:** `{{self.assertion}}`

This is not a preference â€” it is the lesson learned from the taxonomy drift incident (May 2026): `scene_type` values `happy-path` and `adversarial` were removed from `meta.story-taxonomy.yaml` in schema v1.2. The validator (`_pass3_invest.py`) and the gate spec (`meta.invest-gate.yaml`) were never updated. The result: INVEST V and T checks became permanently unsatisfiable for any correctly-authored universe. This went undetected for weeks.

## The Protected Sources

```
nsm/meta.schema.yaml              â€” node types, field rules, integrity rules
nsm/meta.invest-gate.yaml         â€” INVEST quality gate specification
nsm/meta.spidr-gate.yaml          â€” SPIDR decomposition gate specification
nsm/meta.connection-types.yaml    â€” connection type semantics
nsm/meta.story-taxonomy.yaml      â€” story and scene type registry
nsm/meta.genre-profiles.yaml      â€” genre-level check overrides
nsm/meta.reasoning-modules.yaml   â€” reasoning module registry
nsm/meta.variable-injection.yaml  â€” variable injection rules
nsm/meta.domain-vocabulary.yaml   â€” canonical term definitions
nsm/meta.scalability-constraints.yaml â€” known risk registry
docs/PRINCIPLES.md                â€” foundational governance decisions
docs/BUSINESS-RULES.md            â€” the full rule catalog
```

## Enforcement

A `PreToolUse` Claude Code hook (`protect_files.py`) intercepts any `Write` or `Edit` call targeting these files — and any `Bash` or `PowerShell` command that names one and writes to it — and blocks it, telling Claude why on stderr, requiring the project owner to explicitly approve the change in the session. This does not replace PR review â€” it adds a friction point inside the authoring session, before the change is even staged.

The enforcement cascade when a meta file changes:

1. **Validator code** â€” any `_pass3_*.py` file that implements a check defined in the changed meta file must be updated in the same PR
2. **Documentation** â€” `docs/AUTHORING.md` and `docs/README.md` sections covering the changed field or rule must be updated
3. **Reference universes** â€” `universes/career-compass/` and `universes/three-pigs/` must continue to exercise the changed check (pass and fail paths)
4. **Test fixtures** â€” `nsm/test/` must include a fixture for the changed check; if the check condition changed, the fixture's `expected.yaml` must be updated

## Connections

```json
{
  "rules": [],
  "applies_to": ["object.nsm-validator"]
}
```

