```json
{
  "id": "object.cowork-authoring-surface",
  "type": "object",
  "version": "1.0",
  "status": "active",
  "owned_by": "story-complete-team",
  "outcomes": {
    "surface-installed": "the authoring surface is present in every project without per-project setup — a plugin carrying the authoring skill and the MCP server, installed once from a marketplace rather than pasted into each project's instructions",
    "template-inserted": "a schema-conformant node file has been created from the author's prose description, named by convention, placed in the folder its type belongs to, with its connections wired — the author never wrote or reviewed JSON",
    "validation-displayed": "Pass 1-3 findings have been surfaced inside the authoring conversation, translated into plain language, without the author opening a terminal",
    "gap-surfaced": "a precondition with no producing scene has been raised as a question about the missing scene, rather than a dependency being invented to make the check pass"
  },
  "exposes": ["template-inserted", "validation-displayed", "gap-surfaced"],
  "depends_on": ["object.nsm-validator"],
  "tags": ["story-complete", "product-governance"],
  "connections": {
    "scenes": [
      "scene.spec-validated-in-cowork",
      "scene.cowork-validation-silently-skipped"
    ],
    "rules": ["rule.determinism-boundary"],
    "depends_on": ["object.nsm-validator"]
  }
}
```

# Object: The Cowork Authoring Surface

## What This Does

The Cowork authoring surface is how a product manager authors a universe without meeting the schema. It is a plugin: an authoring skill that teaches the model the narrative model and the elicitation order, and the Story Complete MCP server, which gives that model `validate_universe`, `serialize_universe` and `export_context` against the connected folder.

**It is installed, not pasted.** This is the whole difference from what preceded it. The same instructions previously lived in a template a person copied into each project's instructions — a ritual with no prompt to perform it and no signal when it was skipped or when the copy went stale. A plugin installs once and is present in every project after that. The delivery mechanism is the capability; instructions nobody installs are instructions nobody has.

**The author writes prose; the surface owns the structure.** They describe who, where, what must already be true, what success looks like, and what changed. The surface writes the node file, names it by convention, puts it in the folder its type belongs to, and wires the connections. A missing structural field becomes a question in plain language — "what has to have already happened before this is possible?" — not a request to fill in `preconditions[0].source`.

**Findings arrive translated.** A blocking Pass 3 finding reaches the author as *"the model says the candidate can review their match before a match exists — something is out of order"*, not as a rule ID and a field path.

## What It Does Not Do

**It does not enforce.** This is the load-bearing limit of this object and it is not a temporary one. A plugin can declare hooks, and hooks are what make validation something the model cannot skip — but plugin-scope hooks are not fired in this environment, and they are dropped silently rather than reported. A surface that appears to check and does not is worse than one that never claimed to, because the author believes they were checked. So this object claims feedback and nothing more: **the merge gate is what enforces**, and every change authored here meets it at the pull request like every other change.

It does not validate a universe the author cannot see. The MCP server reads the connected folder; a universe the folder does not contain is a universe this surface has no opinion about.

It does not resolve contradictions, weaken a threshold, or invent a dependency to clear a finding. Those are product decisions and spec gaps respectively, and both belong to the author.

It does not author prose. A node it produces is scaffolding until a person has written the narrative content; `status: active` is a claim about human authorship, not about schema conformance.

## What It Depends On

`object.nsm-validator` — the surface runs the same passes as the CLI and the merge gate, through the MCP server rather than through a terminal. The determinism property is preserved end to end: nothing this object exposes calls a model to reach a verdict, and the verdict an author sees in conversation is byte-identical to the one CI will reach.

## Connections

Exercised in `scene.spec-validated-in-cowork`, where the author closes the authoring-validation loop inside one surface, and in `scene.cowork-validation-silently-skipped`, the adversarial counterpart where the surface produces no finding and the author reads that silence as approval. Governed by `rule.determinism-boundary`.

This object supersedes `object.obsidian-plugin`, which was deprecated when the roadmap retired the editor-plugin direction.
