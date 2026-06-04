```json
{
  "id": "object.nsm-validator",
  "type": "object",
  "version": "1.2",
  "status": "active",
  "owned_by": "story-complete-team",
  "outcomes": {
    "validation-passed": "all enabled passes return green; no blocking failures; universe is structurally valid",
    "validation-warned": "all enabled passes complete; at least one warning; no blocking failures; universe is valid with noted issues",
    "validation-failed": "at least one pass returns a blocking failure; universe is structurally invalid",
    "contradiction-flagged": "Pass 3 has detected at least one unresolved contradicts connection and reported it at the severity set by the genre profile"
  },
  "exposes": ["validation-passed", "validation-warned", "validation-failed", "contradiction-flagged"],
  "tags": ["story-complete", "product-governance"],
  "connections": {
    "scenes": [
      "scene.pass1-passed",
      "scene.pass2-passed",
      "scene.pass3-passed",
      "scene.telemetry-validated",
      "scene.universe-fixture-passes",
      "scene.contradiction-flagged"
    ],
    "rules": ["rule.determinism-boundary"]
  }
}
```

# Object: The NSM Validator

## What This Does

The NSM validator is `nsm/validate.py`. It reads all `.md` node files from a universe directory, parses their JSON headers and prose, constructs the universe graph in memory, and runs up to four deterministic validation passes.

**Pass 1 — Schema Conformance.** Every node's JSON header is checked against its type schema in `nsm/meta.schema.yaml`. Required fields must be present. Values must be from the allowed set. ID prefixes must match the node type. Failure is blocking.

**Pass 2 — Reference Resolution.** Every string ID in every `connections` block must resolve to an existing node file. Typed preconditions (`{ source, outcome }`) must resolve — the source node must exist and must declare the named outcome in its `world_change[]` or `outcomes{}` map. Failure is blocking. **Draft node suppression:** nodes with `status: draft` skip all outgoing reference checks in Pass 2 — broken references and incomplete connections are expected while content is in progress. Active stories may reference draft scenes silently (normal working state). Draft stories still have their `scenes[]` checked for stub-target policy.

**Pass 3 — Semantic Graph.** Precondition satisfiability, coverage checks (objects with no scenes, characters in no story, rules unreferenced), INVEST and SPIDR quality gates, cross-story coherence, genre-specific narrative integrity checks (Greimas, Propp, Dramatica, Genette), arc health checks (DEEP framework: stub foundational stories, unestimateable scope, undefined execution sequence), telemetry/instrumentation checks (every `telemetry.event` referenced in a structured `expected_outcomes` or story `success_criteria` resolves to `nsm/meta.instrumentation-registry.yaml`; blocking outcomes without a telemetry binding are unobservable; a universe-level coverage summary is emitted), and the `contradicts` connection check. Severity per check is defined by the universe's genre profile. **Draft node suppression:** nodes with `status: draft` are excluded from the active partition in Pass 3 — they do not participate in coverage checks, precondition satisfiability, or any semantic check. Stories whose `scenes[]` contains a draft scene are deferred from Pass 3 (per-story deferral, not a universe-wide skip).

**Pass 4 — Universe Fixture Assertions.** Universe-level invariants declared in the `universe.` node are evaluated against live node files. Assertions are deterministic field-level checks: `outcome_exists`, `all_reference`, `field_ordered`, `field_unique`, `mutual_exclusion`, `complete_cluster`, `outcome_absent`.

## Genre-Aware Pass Execution

Every validation run is genre-aware. The validator reads the universe node's `genre` field, loads the matching profile from `nsm/meta.genre-profiles.yaml`, and adjusts check severity before running Pass 3. The same check that is `blocking` in `product-spec` may be `warning` or `suppressed` in `episodic-comedy` or `game-campaign`. The genre profile is the source of truth for all severity overrides; the code enforces whatever the profile declares.

**`--genre-report` flag:** Emits a table showing every `check_override_keys` entry with its registry default, the profile's override value, and the effective severity for the target universe. Requires `--universe` or `--path`. Output appears before the pass results in text mode; added as a `genre_report` array per universe in JSON mode.

**`--perspective <tag>` flag:** Activates tag-based node filtering. When the target universe declares `scoped_overlay: true`, only nodes tagged with `<tag>` (plus the universe node) are included in the validation run. Nodes that do not carry the tag are excluded before any pass runs. Designed for large universes where stakeholders need a scoped view — for example, validating only the player-facing portion of a game-campaign universe without loading DM-only material. If the universe does not declare `scoped_overlay: true`, the flag has no effect and a warning is emitted to stderr.

## What It Does Not Do

The validator does not evaluate prose quality. A scene whose prose is vague, generic, or narratively incoherent passes all four passes as long as the structure is correct. Prose quality is the domain of Pass 4 (LLM reasoning modules, registered in `nsm/meta.reasoning-modules.yaml`) and of the spec-author's own review.

The validator does not fix issues. It reports them with specific node IDs, field paths, and reasons. The spec-author returns to `location.authoring-environment` to address them.

The validator does not call external APIs. Every pass is deterministic. Pass 3.5 (constrained LLM for prose preconditions) is available but is a separate invocation, not part of the standard pipeline. The determinism boundary is enforced by `rule.determinism-boundary`.

## What It Depends On

The NSM validator depends on the universe graph (`object.universe-graph`) as input and the node schema (`object.node-schema`) as the definition of validity. Neither dependency is declared in `depends_on` — the validator is the evaluator of both, not a consumer in the product sense.

## Connections

`object.nsm-validator` is exercised in Pass 1, Pass 2, Pass 3, and Pass 4 scenes. It is governed by `rule.determinism-boundary` — every validation pass must be deterministic; no LLM calls are permitted inside the standard pipeline.
