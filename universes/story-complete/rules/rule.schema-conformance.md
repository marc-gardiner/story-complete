```json
{
  "id": "rule.schema-conformance",
  "type": "rule",
  "version": "1.0",
  "status": "active",
  "owned_by": "story-complete-team",
  "category": "reliability",
  "assertion": "Every node file must declare a valid id matching its type prefix, a status in the allowed enum, and all required fields for its node type. Violation blocks the node from passing Pass 1.",
  "applies_to": ["object.nsm-validator"],
  "review_frequency": "on-architecture-change",
  "mitigation": "Pass 1 reports the specific node, field, and invalid or missing value. The fix is always local to the failing file — correct the field and re-run. No graph restructuring required.",
  "tags": ["story-complete", "product-governance"]
}
```

# Rule: Schema Conformance

## The World Physics

Every node in a Story Complete universe is a contract. The JSON header is the machine-readable portion of that contract. If the header is malformed â€” wrong prefix, unknown status, missing required field â€” the contract is unsigned. The node cannot participate in the graph.

**The full assertion:** `{{self.assertion}}`

Schema conformance is Pass 1: the first gate, the lowest bar, the easiest fix. A node that fails Pass 1 cannot proceed to reference resolution, semantic checking, or eval. It does not exist in the graph until its header is correct.

## Specific Checks (Pass 1)

**BR-S1 â€” required fields present.** Every node type declares a minimum field set in `nsm/meta.schema.yaml`. Missing any required field is a block.

**BR-S2 â€” id prefix matches type.** A character whose `id` starts with `scene.` is not a character â€” it is a mistake. The prefix is the only unambiguous identifier of node type.

**BR-S3 â€” status valid enum.** `status` must be one of `[stub, draft, active, deprecated]`. An unknown status means the graph cannot determine whether this node is subject to Pass 3 checks.

**BR-S4/S5 â€” rule field enums.** `category` and `review_frequency` on rule nodes must resolve to registered values. An unregistered category means the rule cannot be classified for coverage reporting.

**BR-S6 â€” universe.universe_role valid.** Role determines which validator checks apply. Unknown roles are a block because the validator cannot choose the right check set.

**BR-S7 â€” universe.genre valid.** Genre must reference a profile in `meta.genre-profiles.yaml`. Unknown genres mean check severity overrides cannot be applied.

**BR-S9 â€” pass_threshold in range.** `pass_threshold` must be in `[0.0, 1.0]`. A threshold of 1.5 is undefined behaviour.

## When the Rule Breaks

A node that fails Pass 1 is reported with the specific field and the expected value. Pass 2 and Pass 3 are not run for that node â€” they would produce noise against a broken base.

## Connections

```json
{
  "rules": [],
  "applies_to": ["object.nsm-validator"]
}
```

