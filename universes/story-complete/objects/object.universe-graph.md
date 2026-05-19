```json
{
  "id": "object.universe-graph",
  "type": "object",
  "version": "1.0",
  "status": "active",
  "owned_by": "story-complete-team",
  "outcomes": {
    "node-authored": "at least one new node file is present in the universe directory with a valid JSON header",
    "graph-valid": "the universe passes Pass 1, Pass 2, Pass 3, and Pass 3L2 with no blocking failures",
    "graph-invalid": "the universe has at least one blocking failure in any pass",
    "contradiction-detected": "at least one scene has a connections.contradicts entry with no documented resolution"
  },
  "exposes": ["node-authored", "graph-valid", "graph-invalid", "contradiction-detected"],
  "tags": ["story-complete", "product-governance"],
  "connections": {
    "scenes": [
      "scene.node-authored",
      "scene.pass1-passed",
      "scene.pass2-passed",
      "scene.pass3-passed",
      "scene.universe-fixture-passes",
      "scene.contradiction-flagged",
      "scene.contradiction-resolved"
    ],
    "rules": [
      "rule.scene-as-fixture",
      "rule.graph-flatness",
      "rule.contradiction-must-resolve"
    ],
    "depends_on": ["object.node-schema"]
  }
}
```

# Object: The Universe Graph

## What This Does

The universe graph is the collection of markdown node files that constitute a Story Complete specification. It is the work product — the thing the spec-author builds, the validator evaluates, and the serializer exports. Each node file is an element of the graph. The edges between them are declared in each node's `connections` block.

The universe graph is not a database. It is a directory of markdown files in a git repository. The graph structure is derived by the validator at evaluation time — there is no persistent graph state. Every validation run reads the files fresh and constructs the graph in memory.

The universe graph has a lifecycle. It begins as an empty directory. It grows as the spec-author adds nodes. It becomes valid when it passes the validator. It becomes useful when it passes the validator and its precondition chains are satisfiable end-to-end. Validity is necessary but not sufficient for usefulness.

## What It Does Not Do

The universe graph does not evaluate itself. It does not catch broken references, detect contradictions, or verify precondition satisfiability. Those are validator responsibilities. The graph is the subject of evaluation, not the evaluator.

The universe graph does not generate downstream artifacts. That is `object.serialized-universe`'s role. The universe graph is the source of truth; the serialized universe is the derived artifact.

## What It Depends On

The universe graph depends on `object.node-schema` to define what valid nodes look like. A node file in the graph that does not conform to the schema is a Pass 1 failure — it exists in the directory but is not a valid graph participant.

## Connections

`object.universe-graph` is exercised in scenes spanning the full spec lifecycle: authoring, validation, contradiction detection, and resolution. It is governed by `rule.scene-as-fixture` (scenes are the test spec), `rule.graph-flatness` (world-state conditions over permutative branching), and `rule.contradiction-must-resolve` (contradicts connections block merge until resolved).
