```json
{
  "id": "scene.pass2-passed",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "story-complete-team",
  "primary_character": "character.spec-author",
  "location": "location.validation-pipeline",
  "object": "object.nsm-validator",
  "scene_type": "threshold",
  "pass_threshold": 0.9,
  "prominence": "major",
  "preconditions": [
    "all nodes in the universe pass Pass 1 schema conformance (scene.pass1-passed outcome: schema-conformant)"
  ],
  "character_state": {
    "emotional": "interested",
    "expectation": "The references are correct \u2014 every connection ID points to a node that exists",
    "fear": "A broken reference to a node that was renamed or not yet authored, cascading into multiple Pass 2 failures"
  },
  "character_state_after": {
    "emotional": "trusting",
    "shift": "The graph is connected \u2014 every reference resolves, every typed precondition points to a real outcome; the universe is a graph, not just a collection of files"
  },
  "world_change": [
    {
      "id": "references-resolved",
      "description": "Every string ID in every connections block resolves to an existing node file; every typed precondition resolves to a declared outcome in the source node",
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
      "id": "scene.pass2-passed/o1",
      "outcome": "**Pass 2 reports PASS with no blocking failures** \u2014 every connection ID resolves to an existing node."
    },
    {
      "id": "scene.pass2-passed/o2",
      "outcome": "**Every typed precondition resolves to a declared outcome** \u2014 `{ source, outcome }` pairs are verified against the source node's `world_change[]`."
    },
    {
      "id": "scene.pass2-passed/o3",
      "outcome": "**No active story references a stub scene in its `scenes[]`** \u2014 stub scenes in active stories are a blocking failure."
    },
    {
      "id": "scene.pass2-passed/o4",
      "outcome": "**Stub nodes referenced in `foreshadows` are reported as warnings, not failures** \u2014 the foreshadows connection type is designed for planned-but-not-yet-authored nodes."
    }
  ],
  "connections": {
    "follows_from": [
      "scene.pass1-passed"
    ],
    "leads_to": [
      "scene.pass3-passed"
    ],
    "rules_in_effect": [
      "rule.determinism-boundary",
      "rule.meta-file-authority"
    ]
  }
}
```

# Scene: Pass 2 Passed

## Setup

Pass 1 has confirmed structural conformance (`scene.pass1-passed` outcome `schema-conformant`). The validator now runs Pass 2: reference resolution. Every string ID in every `connections` block across every node must resolve to an existing file in the universe.

{{character.name}} is most anxious about the typed preconditions — `{ "source": "scene.X", "outcome": "Y" }` pairs where the validator must confirm that `scene.X` exists and that `scene.X.world_change` contains an entry with `id: "Y"`. Mismatched outcome IDs are the most common Pass 2 failure after broken connections.

## The Interaction

Pass 2 reads the full connections graph. For each node, it inspects every connection field — `follows_from`, `leads_to`, `contrasts_with`, `contradicts`, `rules_in_effect`, `scenes`, `character`, `primary_character`, `location`, `object` — and resolves each ID against the universe's node index. Any ID that does not resolve is a blocking failure.

For typed preconditions, Pass 2 resolves the `source` field to a node, then checks the source node's `world_change[]` for an entry with the matching `id`. If the outcome is missing from the source's world_change, the precondition is a blocking failure.

The pass also catches: stub nodes referenced in active story `scenes[]` (block), stub nodes referenced in `follows_from` of active scenes (block), and `foreshadows` references to stubs (warn, not block).

Pass 2 completes:

```
--- Pass 2: Reference Resolution ---
Pass 2: PASS
```

Every reference resolves. The graph is connected.

## Expected Outcomes

- **Pass 2 reports PASS with no blocking failures** — every connection ID resolves to an existing node. `severity: blocking`
- **Every typed precondition resolves to a declared outcome** — `{ source, outcome }` pairs are verified against the source node's `world_change[]`. `severity: blocking`
- **No active story references a stub scene in its `scenes[]`** — stub scenes in active stories are a blocking failure. `severity: blocking`
- **Stub nodes referenced in `foreshadows` are reported as warnings, not failures** — the foreshadows connection type is designed for planned-but-not-yet-authored nodes. `severity: warning`

## When It Goes Wrong

**A connection references a renamed node.** `"follows_from": ["scene.schema-review"]` but the scene was renamed to `scene.schema-consulted`. Pass 2: "broken reference: scene.schema-review does not exist." {{character.name}} updates the connection ID.

**A typed precondition names an outcome not declared in the source node.** `{ "source": "scene.node-authored", "outcome": "file-saved" }` but `scene.node-authored.world_change` declares `node-authored`, not `file-saved`. Pass 2: "typed precondition outcome mismatch: scene.node-authored does not declare outcome 'file-saved'." {{character.name}} corrects the outcome ID.

**A stub scene is referenced in an active story's `scenes[]`.** The validator blocks: "scene.architecture-brief-generated has status: stub and is referenced in scenes[] of active story story.stakeholder-handoff." The story must be set to `status: draft` or the stub reference must be moved to `foreshadows`.

## World Change

After this scene, the universe graph is confirmed connected. Every reference resolves. Every typed precondition has a satisfying source. `references-resolved` is produced.

Pass 3 is next: semantic graph checks. The graph is connected; whether it makes sense is the next question.

## Connections

This scene follows from `scene.pass1-passed` and leads to `scene.pass3-passed`.
