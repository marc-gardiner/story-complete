```json
{
  "id": "scene.pass1-passed",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "story-complete-team",
  "primary_character": "character.spec-author",
  "location": "location.validation-pipeline",
  "object": "object.nsm-validator",
  "scene_type": [
    "resolution",
    "happy-path"
  ],
  "pass_threshold": 0.9,
  "prominence": "major",
  "preconditions": [
    {
      "source": "scene.node-authored",
      "outcome": "node-authored"
    }
  ],
  "character_state": {
    "emotional": "anxious",
    "expectation": "The validator will find at least one issue \u2014 a missing field, a wrong value, something overlooked",
    "fear": "A cascade of Pass 1 failures requiring significant rework of nodes that seemed correct"
  },
  "character_state_after": {
    "emotional": "trusting",
    "shift": "Pass 1 green means the structural contract has been met; the schema was followed correctly; the foundation is sound"
  },
  "world_change": [
    {
      "id": "schema-conformant",
      "description": "Every node in the universe has been confirmed structurally valid by Pass 1: correct id prefix, all required fields present with valid values, all allowed enum values used",
      "outcome_type": "verification"
    }
  ],
  "tags": [
    "story-complete",
    "product-governance",
    "happy-path"
  ],
  "expected_outcomes": [
    {
      "id": "scene.pass1-passed/o1",
      "outcome": "**Pass 1 reports PASS with no failures** \u2014 every node has all required fields with valid values."
    },
    {
      "id": "scene.pass1-passed/o2",
      "outcome": "**The validator names the universe and the pass in its output** \u2014 the output is unambiguous about which universe was validated."
    },
    {
      "id": "scene.pass1-passed/o3",
      "outcome": "**The output is deterministic** \u2014 running the validator again immediately produces the same result."
    },
    {
      "id": "scene.pass1-passed/o4",
      "outcome": "**The time to complete Pass 1 is under 1 second for universes with fewer than 50 nodes** \u2014 Pass 1 is a structural scan, not a graph traversal; it must be fast enough not to interrupt the authoring flow."
    }
  ],
  "connections": {
    "follows_from": [
      "scene.node-authored"
    ],
    "leads_to": [
      "scene.pass2-passed"
    ],
    "contrasts_with": [
      "scene.contradiction-flagged"
    ],
    "rules_in_effect": [
      "rule.determinism-boundary",
      "rule.scene-as-fixture"
    ]
  }
}
```

# Scene: Pass 1 Passed

## Setup

{{character.name}} has authored one or more node files (`scene.node-authored` outcome `node-authored`). The files are saved. The validator has not yet run.

They are in `location.validation-pipeline`. The command is `python nsm/validate.py --universe {name}`. Or the pre-commit hook runs it automatically when they attempt a commit. Either way, Pass 1 is about to evaluate every JSON header in the universe.

Pass 1 is the first judgment. {{character.name}} knows from experience that the most common failures here are omitted `owned_by` fields, incorrect id prefixes (typing `scene.` when the file should be `character.`), and invalid enum values for `status` or `category`. They believe they caught these. The validator will confirm.

## The Interaction

The validator runs `python nsm/validate.py`. It discovers all `.md` files in the universe directory, parses each JSON header, and checks every field against the schema for that node type.

For each node, Pass 1 checks: does the id match the type prefix? Are all required fields present? Are enum fields set to allowed values? Is `pass_threshold` between 0.0 and 1.0? Is `eval_result` immutable (no edit history after creation)? Are the `pass1_warn_required` fields present (BR-S14 — character provenance fields emit a WARNING when absent, not a block)?

The enum question is not asked field by field. Pass 1 reads the `enum_enforcement` table in `nsm/meta.schema.yaml` — the list of every field that declares a controlled vocabulary, and the registry its values must be drawn from — and checks each one (BR-S17). This includes the nested case: `world_change[].outcome_type` is checked on every outcome of every scene, not just at the top level of the header. A field with a declared vocabulary and no enforcement is the failure this table exists to prevent.

Pass 1 completes. The output reads:

```
--- Pass 1: Schema Conformance ---
Pass 1: PASS
```

No failures. Every node's structure conforms to the schema. If any character node is missing a provenance field (`aliases`, `family_relationships`, `true_identity`, `backstory_source`, `motivation_source`), Pass 1 emits a warning but still reports PASS — these fields are encouraged but not required for structural validity (BR-S14).

## Expected Outcomes

- **Pass 1 reports PASS with no failures** — every node has all required fields with valid values. `severity: blocking`
- **The validator names the universe and the pass in its output** — the output is unambiguous about which universe was validated. `severity: blocking`
- **The output is deterministic** — running the validator again immediately produces the same result. `severity: blocking`
- **The time to complete Pass 1 is under 1 second for universes with fewer than 50 nodes** — Pass 1 is a structural scan, not a graph traversal; it must be fast enough not to interrupt the authoring flow. `severity: warning`

## When It Goes Wrong

**An id prefix mismatch is found.** A character file has `"id": "scene.spec-author"` — the prefix is wrong. Pass 1 reports: "character.spec-author (in file character.spec-author.md): id prefix mismatch — expected 'character.', found 'scene.'." {{character.name}} corrects the id and re-runs.

**A required field is missing.** The validator reports: "scene.schema-consulted missing required field: owned_by." {{character.name}} adds the field and re-runs. This is the most common Pass 1 failure mode.

**An invalid enum value is found.** `"status": "completed"` — not in the allowed list. Pass 1 reports the specific node, field, and invalid value. {{character.name}} replaces with `"status": "active"`.

**An invented value is found in a vocabulary field.** A scene declares `"prominence": "high"`, or an outcome declares `"outcome_type": "information-disclosed"`. Both are plausible words and neither is a legal value — `prominence` is `[minor, moderate, major]`, `outcome_type` is `[signal, explanation, state-change, verification]`. Pass 1 blocks, naming the field, the invented value, and the allowed set (BR-S17). This is the cheapest possible moment to catch it. The alternative is not a later error — it is no error: the value survives, the coverage checks that read the field skip it silently, and the universe reports clean for the rest of its life.

**A stub node has an incomplete header.** A stub node is exempt from prose section checks but still requires `id`, `type`, `version`, and `status`. If any of these are missing or malformed, Pass 1 fails. Stubs are not exempt from structural conformance — they are exempt from semantic graph checks (Pass 3).

## World Change

After this scene, the universe has `object.nsm-validator` outcome `validation-passed` (at the Pass 1 level). The `schema-conformant` world-change outcome is produced: every node's structure has been verified.

Pass 2 is next. The structural foundation is confirmed. Reference resolution is the next question.

## Connections

This scene follows from `scene.node-authored`. It leads to `scene.pass2-passed`. It contrasts with `scene.contradiction-flagged` — the same character and location and validator, but a different outcome.
