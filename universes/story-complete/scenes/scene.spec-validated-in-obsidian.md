```json
{
  "id": "scene.spec-validated-in-obsidian",
  "type": "scene",
  "version": "1.1",
  "status": "deprecated",
  "owned_by": "story-complete-team",
  "primary_character": "character.spec-author",
  "location": "location.authoring-environment",
  "object": "object.obsidian-plugin",
  "scene_type": [
    "threshold",
    "happy-path",
    "resolution"
  ],
  "pass_threshold": 0.85,
  "prominence": "moderate",
  "preconditions": [
    "node-authored: at least one node file exists in the universe directory with a complete JSON header and required prose sections (scene.node-authored outcome)"
  ],
  "character_state": {
    "emotional": "interested",
    "expectation": "The plugin will surface Pass 1 failures inline without requiring a terminal context switch, collapsing the feedback loop to the current editing session",
    "fear": "The plugin's validation feedback will be slower or less precise than running the validator from the terminal \u2014 producing a degraded experience that makes the context switch preferable"
  },
  "character_state_after": {
    "emotional": "satisfied",
    "shift": "The feedback loop has compressed from minutes to seconds \u2014 schema conformance is visible in the editor without leaving the authoring surface; the iteration cycle is now measured in keystrokes, not context switches"
  },
  "world_change": [
    {
      "id": "validation-displayed",
      "description": "Pass 1-3 validation results are displayed inline in the Obsidian editor, showing node IDs, field paths, and issue reasons for all failures and warnings without requiring a terminal",
      "outcome_type": "signal"
    },
    {
      "id": "validation-explained",
      "description": "The spec-author has read the inline annotations and can identify the specific field causing each failure \u2014 the annotations are actionable, not just indicative; the spec-author knows what to correct without consulting external documentation",
      "outcome_type": "explanation"
    },
    {
      "id": "authoring-loop-closed",
      "description": "The spec-author has corrected at least one validation issue without leaving the Obsidian editor, demonstrating that the plugin closes the authoring-validation feedback loop within a single surface",
      "outcome_type": "state-change"
    }
  ],
  "tags": [
    "story-complete",
    "product-governance",
    "phase-5"
  ],
  "expected_outcomes": [
    {
      "id": "scene.spec-validated-in-obsidian/o1",
      "outcome": "**Validation failures are displayed inline within 2 seconds of file save** \u2014 the feedback latency does not force a terminal context switch to remain efficient."
    },
    {
      "id": "scene.spec-validated-in-obsidian/o2",
      "outcome": "**Every inline annotation includes the node ID, field path, and issue reason** \u2014 the annotation is actionable; the spec-author does not need to open the validator report to understand the issue."
    },
    {
      "id": "scene.spec-validated-in-obsidian/o3",
      "outcome": "**Re-saving after a correction clears the resolved annotation** \u2014 the plugin does not persist stale results; each save produces a fresh validation run."
    },
    {
      "id": "scene.spec-validated-in-obsidian/o4",
      "outcome": "**The spec-author corrects at least one issue without opening a terminal** \u2014 the closed feedback loop is demonstrated, not just available."
    }
  ],
  "connections": {
    "follows_from": [
      "scene.node-authored"
    ],
    "contrasts_with": [],
    "rules_in_effect": [
      "rule.determinism-boundary",
      "rule.scene-as-fixture"
    ]
  }
}
```

# Scene: Spec Validated in Obsidian — deprecated

**Deprecated 2026-07-21** alongside `object.obsidian-plugin`. The capability this scene
was the fixture for was retired; the journey it describes continues in
`scene.spec-validated-in-cowork`, against a different surface. Kept, rather than deleted,
because an object needs a scene to be exercised by and a retired capability should not have
to pretend it still has a live one.

## Setup

{{character.name}} has authored a node (`scene.node-authored` outcome `node-authored`). The node file exists in the universe directory with a complete JSON header and all required prose sections. They are in the Obsidian editor — `location.authoring-environment` in the Obsidian context rather than the command line.

The Obsidian plugin is installed and configured. The plugin has the universe directory set as its root and has been granted read access to the `nsm/` schema files. On the prior file save, the plugin ran validation and surfaced the results. {{character.name}} is reading the inline feedback.

## The Interaction

The plugin has decorated the current file with validation results. In the JSON header block, a missing field is highlighted in amber — `owned_by` is absent. The plugin panel on the right shows: `Pass 1 FAIL: scene.new-scene missing required field: owned_by`. The node ID, the field path, and the reason are all visible without opening a terminal.

{{character.name}} adds the missing field inline. On save, the plugin re-runs Pass 1. The highlight clears. The panel updates: `Pass 1 PASS`.

They scroll to the connections block. The plugin has flagged a broken reference: `connections.follows_from[0]` references `scene.prior-scene` which does not exist. The Pass 2 failure is shown inline as a red decoration on the broken ID. {{character.name}} corrects the reference to the correct existing node ID, saves, and the decoration clears.

The plugin's sidebar panel now shows: `Pass 1 PASS, Pass 2 PASS, Pass 3 WARN (1 issue)`. The warning is an INVEST I signal — the story this scene will be added to has a `follows_from` connection, making the whole story dependent. {{character.name}} reads the warning and acknowledges it as an expected design choice.

The feedback loop is complete: the spec-author authored, corrected, and validated without leaving the editor.

## Expected Outcomes

- **Validation failures are displayed inline within 2 seconds of file save** — the feedback latency does not force a terminal context switch to remain efficient.
- **Every inline annotation includes the node ID, field path, and issue reason** — the annotation is actionable; the spec-author does not need to open the validator report to understand the issue.
- **Re-saving after a correction clears the resolved annotation** — the plugin does not persist stale results; each save produces a fresh validation run.
- **The spec-author corrects at least one issue without opening a terminal** — the closed feedback loop is demonstrated, not just available.

## When It Goes Wrong

**The plugin displays stale results after an edit.** The spec-author corrects a missing field, saves, but the annotation remains. The plugin's file watcher has not triggered a re-run. {{character.name}} manually triggers validation from the command palette. The stale annotation clears.

**The plugin surfaces a false positive.** The plugin reports a broken reference to `rule.graph-flatness` but the file exists in the universe directory. The plugin's node index is stale — it was built before `rule.graph-flatness.md` was created in this session. {{character.name}} triggers a full universe re-index from the command palette. The false positive clears.

**The plugin's Pass 3 output is incomplete.** The plugin shows only Pass 1 and Pass 2 results — Pass 3 is not surfaced. This is a known Phase 5 Wave 2 limitation: Pass 3 requires the full universe in memory and runs on save only when the universe is under 50 nodes. For larger universes, the spec-author uses the CLI for Pass 3. The plugin surfaces a banner: "Pass 3 deferred — universe too large for inline analysis; run `python nsm/validate.py` for full results."

## World Change

After this scene, the spec-author has experienced the compressed authoring-validation loop. `validation-displayed` is produced: inline validation results appeared without a context switch. `authoring-loop-closed` is produced: the spec-author corrected a real issue without leaving the editor. The authoring surface and the validation surface are now unified.

## Connections

This scene follows from `scene.node-authored`. It contrasts with `scene.contradiction-flagged` — the adversarial counterpart where a spec contradiction requires resolution rather than schema correction.
