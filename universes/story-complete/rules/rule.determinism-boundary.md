```json
{
  "id": "rule.determinism-boundary",
  "type": "rule",
  "version": "1.0",
  "status": "active",
  "owned_by": "story-complete-team",
  "category": "reliability",
  "assertion": "No LLM API call may be made inside the graph parser, integrity checker, serializer, or any Pass 1-3 validation module. All LLM calls must be registered as named reasoning modules in nsm/meta.reasoning-modules.yaml and invoked only via the Pass 4 interface.",
  "applies_to": ["object.nsm-validator", "object.serialized-universe"],
  "review_frequency": "on-architecture-change",
  "mitigation": "Any feature that requires LLM reasoning is implemented as a Pass 4 reasoning module. Deterministic passes always run first. Pass 4 is invoked separately and explicitly.",
  "actant_roles": {
    "story.spec-authoring": "Helper",
    "story.validation-driven-iteration": "Helper",
    "story.export-and-consume": "Helper",
    "story.contradiction-resolution": "Helper",
    "story.stakeholder-handoff": "Helper",
    "story.ai-assisted-authoring": "Helper",
    "story.plugin-assisted-authoring": "Helper",
    "story.delivery-export": "Helper",
    "story.ratification": "Helper",
    "story.continuity-conformance": "Helper"
  },
  "tags": ["story-complete", "product-governance"]
}
```

# Rule: Determinism Boundary

## The World Physics

In this story-world, the validator and the serializer always produce the same output for the same input. This is not a design choice — it is a law. A validation pass that calls an LLM to evaluate a precondition is not deterministic. Its results depend on the model version, the prompt, the temperature, the context window, and conditions the spec-author cannot control. A failing CI check that passes on re-run without any change is a broken CI check.

**The full assertion:** `{{self.assertion}}`

The boundary is architectural: Pass 1, Pass 2, Pass 3, and Pass 4 are implemented using only Python standard library and PyYAML. No network calls. No model invocations. No probabilistic evaluation. The determinism is enforced by dependency: the validation modules import nothing that could reach the network.

LLM reasoning belongs in Pass 4. Pass 4 is opt-in, explicitly invoked, and its outputs are advisory (logged, not blocking by default). A failing Pass 4 result is a signal to the author, not a blocked merge.

## Why This Rule Exists

Reproducibility is the core value proposition of the integrity checker. A spec-author who runs the validator and gets a clean pass needs to trust that the same pass will run in CI and produce the same result. If any validation step is probabilistic, that trust is broken. The spec-author cannot know whether a clean local run will translate to a clean CI run.

The boundary also protects the validator from model drift. LLM outputs change between model versions, between API versions, and between prompt iterations. A validator that embeds LLM calls embeds a moving dependency. The determinism boundary keeps the validator's behavior fixed to its code version.

## When the Rule Breaks

If an LLM call is made inside Pass 1-3 validation or the serializer, the rule is violated. The consequence is non-reproducibility: two validation runs of the same universe may produce different results. This is indistinguishable from a flaky test and destroys confidence in the system.

**Mitigation:** `{{self.mitigation}}`

## Applies To

This rule governs `{{self.applies_to.0}}` and `{{self.applies_to.1}}`. Both must be deterministic. Any future tool in the deterministic pipeline must declare compliance with this rule in its `rules` connection and implement accordingly.
