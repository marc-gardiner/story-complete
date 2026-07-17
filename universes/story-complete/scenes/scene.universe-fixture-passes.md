```json
{
  "id": "scene.universe-fixture-passes",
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
      "source": "scene.pass3-passed",
      "outcome": "semantic-graph-valid"
    }
  ],
  "character_state": {
    "emotional": "confident",
    "expectation": "The universe-level assertions will pass \u2014 they were designed to match the invariants that are actually present in the universe",
    "fear": "A universe assertion that was authored incorrectly or that references an outcome that was renamed"
  },
  "character_state_after": {
    "emotional": "proud",
    "shift": "The universe is fully validated \u2014 structural, referential, semantic, and domain-invariant checks all passed; the spec is ready to export"
  },
  "world_change": [
    {
      "id": "universe-assertions-satisfied",
      "description": "Pass 4 has confirmed that all universe-level fixture assertions hold against the current node files: every declared outcome exists, every required reference is present, every ordered field sequence is correct",
      "outcome_type": "verification"
    },
    {
      "id": "validation-complete",
      "description": "All four validation passes have passed; the universe is structurally, referentially, semantically, and domain-invariantly valid; the spec is ready to export",
      "outcome_type": "signal"
    }
  ],
  "tags": [
    "story-complete",
    "product-governance",
    "happy-path"
  ],
  "expected_outcomes": [
    {
      "id": "scene.universe-fixture-passes/o1",
      "outcome": "**Pass 4 reports PASS for all universe assertions** \u2014 every declared invariant holds against the current node files."
    },
    {
      "id": "scene.universe-fixture-passes/o2",
      "outcome": "**Assertion failures report the specific assertion ID, the subject node, the field, and the actual value found** \u2014 failures are actionable, not cryptic."
    },
    {
      "id": "scene.universe-fixture-passes/o3",
      "outcome": "**The universe node's assertions are specific enough to catch drift** \u2014 assertions that always pass regardless of universe content are not useful assertions. At least one assertion exercises a structural constraint that could plausibly fail."
    }
  ],
  "connections": {
    "follows_from": [
      "scene.pass3-passed"
    ],
    "leads_to": [
      "scene.universe-serialized"
    ],
    "rules_in_effect": [
      "rule.determinism-boundary",
      "rule.invest-gate"
    ]
  }
}
```

# Scene: Universe Fixture Passes

## Setup

Pass 3 has confirmed semantic graph validity (`scene.pass3-passed` outcome `semantic-graph-valid`). Pass 4 now runs: universe fixture assertions. These are the domain-specific invariants declared in the `universe.` node — the assertions that capture what is true about this specific universe that would not be caught by the generic schema and graph checks.

Pass 4 is not generic. It is specific. `outcome_exists` checks that a named object declares a particular outcome. `all_reference` checks that every node in a subject set references a particular target in a particular field. `field_ordered` checks that a field value is strictly ordered across a set of nodes. These are the invariants the spec-author decided were load-bearing enough to express as machine-checkable assertions.

{{character.name}} designed these assertions when they authored the `universe.` node. They are running against the spec they wrote. If the assertions fail, either the spec has drifted from the invariants or the assertions were authored incorrectly.

## The Interaction

Pass 4 loads the `universe.` node. It reads the `assertions[]` array. For each assertion, it queries the live node files.

For `outcome_exists` assertions: the named object node must have a `world_change` entry with the named `id` or an `outcomes{}` map entry with the named key.

For `all_reference` assertions: every node in the `subjects` list must have the required target in the specified field path.

For `field_ordered`, `field_unique`, `mutual_exclusion`, `complete_cluster`, and `outcome_absent` assertions: field-level queries against the live nodes.

The assertions pass. The output reads:

```
--- Pass 4: Universe Fixture Assertions ---
Pass 4: PASS
```

The universe is fully validated. All four passes green.

## Expected Outcomes

- **Pass 4 reports PASS for all universe assertions** — every declared invariant holds against the current node files. `severity: blocking`
- **Assertion failures report the specific assertion ID, the subject node, the field, and the actual value found** — failures are actionable, not cryptic. `severity: blocking`
- **The universe node's assertions are specific enough to catch drift** — assertions that always pass regardless of universe content are not useful assertions. At least one assertion exercises a structural constraint that could plausibly fail. `severity: warning`

## When It Goes Wrong

**An `outcome_exists` assertion fails because an outcome was renamed.** `object.nsm-validator` originally declared `validation-pass` and the assertion checks for `validation-passed`. The outcome was renamed in a schema refactor but the assertion was not updated. Pass 4 fails: "outcome_exists FAILED: object.nsm-validator does not declare outcome 'validation-passed'." {{character.name}} updates either the object node or the assertion to make them consistent.

**An `all_reference` assertion fails because a new scene was added without the required `rules_in_effect` entry.** The universe asserts that all validation-pass scenes reference `rule.determinism-boundary`. A new scene was added that exercises the validator but omits this rule from `rules_in_effect`. Pass 4 catches it. {{character.name}} adds the missing reference.

## World Change

After this scene, the universe has completed full validation: Pass 1, Pass 2, Pass 3, and Pass 4 have all passed. The `universe-assertions-satisfied` outcome is produced. The universe is ready to export.

## Connections

This scene follows from `scene.pass3-passed` and leads to `scene.universe-serialized`.
