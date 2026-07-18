```json
{
  "id": "rule.scene-as-fixture",
  "type": "rule",
  "version": "1.0",
  "status": "active",
  "owned_by": "story-complete-team",
  "category": "reliability",
  "assertion": "The scene file is the test fixture. The Setup section is the fixture input. The Expected Outcomes section is the assertion list. The When It Goes Wrong section is the adversarial case set. No separate fixture file may exist for a scene's test inputs.",
  "applies_to": ["object.universe-graph"],
  "review_frequency": "on-architecture-change",
  "mitigation": "When a test case cannot be expressed in a scene's Setup/Expected Outcomes/When It Goes Wrong sections, the test case reveals a spec gap. Author a new scene or refine the existing one rather than creating a parallel fixture file.",
  "actant_roles": {
    "story.spec-authoring": "Helper",
    "story.validation-driven-iteration": "Helper",
    "story.contradiction-resolution": "Helper",
    "story.stakeholder-handoff": "Helper",
    "story.ai-assisted-authoring": "Helper",
    "story.plugin-assisted-authoring": "Helper",
    "story.continuity-conformance": "Helper"
  },
  "tags": ["story-complete", "product-governance"]
}
```

# Rule: Scene as Fixture

## The World Physics

In this story-world, the scene file and the test fixture are the same thing. There is no parallel directory of fixture files, no separate JSON describing the test inputs, no external test configuration that references the scene. The scene is the fixture.

**The full assertion:** `{{self.assertion}}`

The Setup section defines the world state at scene entry — the fixture input. The Expected Outcomes section lists what must be true when the scene completes successfully — the assertions. The When It Goes Wrong section describes adversarial cases — the negative test cases. A test runner that evaluates a scene reads these three sections. A reviewer who wants to understand how a scene is tested reads the same file.

## Why This Rule Exists

Fixture files drift. A scene that has a parallel fixture file has two sources of truth: the prose description of what the scene does and the structured description of how to test it. When the scene is updated, the fixture may not be. When the fixture is updated, the scene may not be. The divergence is invisible until a test fails with a result that contradicts the spec.

The scene-as-fixture rule eliminates the divergence by eliminating the fixture file. The scene's Setup section is both the specification of the input state and the fixture configuration. They cannot diverge because they are the same text.

The rule also enforces a discipline on scene prose: the Setup section must be specific enough to serve as a test fixture. A Setup that says "the character has completed some prior steps" is not a fixture. A Setup that says "the character has reached scene.schema-consulted outcome `authoring-schema-reviewed`" is a fixture.

## When the Rule Breaks

Creating a separate fixture file for a scene's test inputs is the violation. The consequence is spec-fixture divergence and the loss of the scene as a single source of truth.

**Mitigation:** `{{self.mitigation}}`

## Applies To

This rule governs `{{self.applies_to.0}}`. Every scene in every universe in the Story Complete corpus is governed by this rule. It is not optional and it is not genre-specific.
