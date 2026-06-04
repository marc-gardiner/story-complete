```json
{
  "id": "object.node-schema",
  "type": "object",
  "version": "1.0",
  "status": "active",
  "owned_by": "story-complete-team",
  "outcomes": {
    "schema-conformant": "node file has all required fields, valid values, and correct id prefix for its type",
    "schema-violation": "node file is missing a required field, has an invalid value, or uses an incorrect id prefix"
  },
  "exposes": ["schema-conformant", "schema-violation"],
  "tags": ["story-complete", "product-governance"],
  "connections": {
    "scenes": ["scene.schema-consulted", "scene.node-authored"],
    "rules": ["rule.determinism-boundary"]
  }
}
```

# Object: The Node Schema

## What This Does

The node schema is the authoring contract. It defines every valid node type in Story Complete, every required field per type, every allowed value, and every required narrative section. The spec-author consults it before authoring any new node. The validator enforces it in Pass 1.

The schema is not a style guide. It is a machine-parseable definition of what a valid node looks like. When the spec-author creates a scene node without a `location` field, Pass 1 fails with a specific error. When an object node uses a status value not in the allowed list, Pass 1 fails. The schema is the physics of the authoring surface.

In practice, the node schema is `nsm/meta.schema.yaml`, accompanied by `nsm/meta.connection-types.yaml` (edge type definitions), `nsm/meta.genre-profiles.yaml` (genre override rules), `nsm/meta.domain-vocabulary.yaml` (controlled vocabulary terms), and `nsm/meta.emotion-vocabulary.yaml` (the canonical emotional-state terms validated by BR-I16). These files together constitute the schema object. Telemetry references are validated against a separate per-universe registry, `nsm/meta.instrumentation-registry.yaml`, which is read by the validator's telemetry pass rather than being part of the schema definition itself.

## What It Does Not Do

The node schema does not evaluate whether the content of a node is correct — only whether the structure is valid. A scene node with a `location` field pointing to a location that does not exist passes Pass 1. Pass 2 catches broken references. A scene with a coherent structure but an incoherent narrative passes Pass 1 and Pass 2. Pass 4 evaluates prose coherence.

The schema does not generate nodes. It constrains what an authored node may look like. The authoring surface (the spec-author, or eventually `object.llm-authoring-layer`) produces the content. The schema evaluates the structure.

## What It Depends On

The node schema is the foundational object. No other object in the Story Complete system depends on it — all other objects are evaluated against it. The schema is the root.

## Connections

`object.node-schema` is exercised in `scene.schema-consulted` and `scene.node-authored`. It is the reference consulted before authoring begins and the constraint enforced by Pass 1 of the validator.
