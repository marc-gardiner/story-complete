```json
{
  "id": "rule.graph-flatness",
  "type": "rule",
  "version": "1.0",
  "status": "active",
  "owned_by": "story-complete-team",
  "category": "scalability",
  "assertion": "When an arc or story sequence could produce multiple branches based on varying inputs, model the variable as a world-state condition node and keep the graph flat. Do not author N separate story paths when one story with a condition-typed precondition suffices.",
  "applies_to": ["object.universe-graph"],
  "review_frequency": "on-architecture-change",
  "escalation_threshold": "Any story arc where the number of authored paths grows proportionally with the number of input variants — N inputs producing N paths — is a violation candidate. Review when a universe exceeds 3 stories that differ only in a single world-state variable.",
  "mitigation": "Author a condition node to name the world state. Make the obligation constant (the thing all paths share). Make the variable a precondition on the downstream story that references the condition. The Tarokka card reading in the Curse of Strahd universe is the canonical example.",
  "actant_roles": {
    "story.validation-driven-iteration": "Helper"
  },
  "tags": ["story-complete", "product-governance"]
}
```

# Rule: Graph Flatness

## The World Physics

In this story-world, the graph does not branch when a condition can be named. When a story arc could produce multiple paths — one for each possible value of some world-state variable — the rule requires that the variable be modeled as a condition node and the graph remain flat. The obligation (the shared constant) is authored once. The variable is a precondition on the downstream story.

**The full assertion:** `{{self.assertion}}`

The canonical example is the Tarokka card reading in the Curse of Strahd universe. The Tarokka reading could produce ten different outcomes (each card names a different artifact location). The naive model would produce ten separate story paths, one for each possible location. The correct model produces one `story.tarokka-reading` that sets `condition.artifact-location-known`, and downstream stories that reference the condition as a precondition. The obligation — gather the artifacts — is constant. The location variable is the condition. The graph has one path, not ten.

## Why This Rule Exists

Permutative branching is the most common scaling failure in narrative-modelling systems. Every branch doubles the authoring and maintenance burden. A universe that models a four-option decision tree as four parallel story paths has four times the number of scenes to author, validate, and keep consistent. When any shared element changes, it changes in four places instead of one.

Condition nodes exist precisely to eliminate this pattern. A condition is a named world state. When a condition is referenced as a precondition, the validator checks whether any prior scene in a story containing this scene can produce the condition via its `world_change`. The condition is the flat representation of what would otherwise be a branch.

## When the Rule Breaks

The escalation signal is proportional path growth: N input variants producing N story paths. When a spec-author is about to author a third story that differs from two existing stories only in the value of one world-state variable, they should stop and author a condition node instead.

**Escalation threshold:** `{{self.escalation_threshold}}`

**Mitigation:** `{{self.mitigation}}`

## Applies To

This rule governs `{{self.applies_to.0}}`. It is a design constraint on how the universe graph is structured, not a validator check that fires automatically. The spec-author applies it during authoring. It is enforced by review.
